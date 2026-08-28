from __future__ import annotations

import io
import json
import uuid
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, List, Union

from src.core.schema_models import CoreRecord
from src.core.versioning import IdentityMode, IdentityPolicy
from src.parser.base import BaseParser
from src.parser.source_adapters import (
    SourceAdapterRecord,
    adapter_record,
    deterministic_uuid,
    iso_timestamp,
    stable_id,
)


@dataclass(frozen=True)
class _ChatGPTMaterial:
    source_state: dict[str, Any]
    raw_text: str
    normalized_text: str
    timestamp: datetime | None
    conversation_id: str | None
    message_id: str | None
    legacy_source_id: str | None
    presentation_title: str
    presentation_role: str


class ChatGPTParser(BaseParser):
    """Parser for a Privacy Center conversations export."""

    PARSER_VERSION = "1.0.1"

    def parse(self, path: str) -> List[CoreRecord]:
        records: list[CoreRecord] = []
        if not zipfile.is_zipfile(path):
            return records

        with zipfile.ZipFile(path, "r") as outer_zip:
            for name in outer_zip.namelist():
                if not name.lower().endswith(".zip") or "conversations" not in name.lower():
                    continue
                with outer_zip.open(name) as inner_zip_file:
                    with zipfile.ZipFile(io.BytesIO(inner_zip_file.read()), "r") as inner_zip:
                        for inner_name in inner_zip.namelist():
                            if not (
                                inner_name.endswith(".json")
                                and inner_name.startswith("conversations-")
                            ):
                                continue
                            with inner_zip.open(inner_name) as json_file:
                                try:
                                    data = json.load(json_file)
                                except json.JSONDecodeError:
                                    continue
                            records.extend(
                                self._legacy_records_from_conversation_list(
                                    data,
                                    source_file=f"{name}!{inner_name}",
                                    ingestion_timestamp=datetime.now(timezone.utc),
                                )
                            )
        return records

    def build_v4_records(
        self, path: str, *, ingestion_timestamp: datetime
    ) -> list[SourceAdapterRecord]:
        """Build V4 material without UUID or execution-clock identity fallbacks."""
        records: list[SourceAdapterRecord] = []
        if not zipfile.is_zipfile(path):
            return records

        with zipfile.ZipFile(path, "r") as outer_zip:
            for name in outer_zip.namelist():
                if not name.lower().endswith(".zip") or "conversations" not in name.lower():
                    continue
                with outer_zip.open(name) as inner_zip_file:
                    with zipfile.ZipFile(io.BytesIO(inner_zip_file.read()), "r") as inner_zip:
                        for inner_name in inner_zip.namelist():
                            if not (
                                inner_name.endswith(".json")
                                and inner_name.startswith("conversations-")
                            ):
                                continue
                            with inner_zip.open(inner_name) as json_file:
                                try:
                                    data = json.load(json_file)
                                except json.JSONDecodeError:
                                    continue
                            records.extend(
                                self.build_v4_records_from_conversation_list(
                                    data,
                                    ingestion_timestamp=ingestion_timestamp,
                                )
                            )
        return records

    def _parse_conversation_list(
        self, data: Union[list, dict], source_file: str
    ) -> List[CoreRecord]:
        """Compatibility entrypoint retained for existing callers."""
        return self._legacy_records_from_conversation_list(
            data,
            source_file=source_file,
            ingestion_timestamp=datetime.now(timezone.utc),
        )

    @staticmethod
    def _native_id(value: Any) -> str | None:
        if type(value) is not str or not value.strip():
            return None
        return value

    @staticmethod
    def _source_timestamp(value: Any) -> datetime | None:
        try:
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                return datetime.fromtimestamp(value, tz=timezone.utc)
            if isinstance(value, str) and value.strip():
                return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except (OverflowError, OSError, ValueError):
            return None
        return None

    @staticmethod
    def _extract_text_from_message(msg: dict) -> str:
        content = msg.get("content")
        if not content:
            return ""
        if isinstance(content, str):
            return content
        if isinstance(content, dict):
            parts = content.get("parts")
            if isinstance(parts, list):
                for part in parts:
                    if isinstance(part, str) and part:
                        return part
            text = content.get("text")
            if isinstance(text, str) and text:
                return text
            return json.dumps(content, ensure_ascii=False, sort_keys=True)
        return str(content)

    def _materials_from_conversation(self, conversation: dict) -> list[_ChatGPTMaterial]:
        source_title = conversation.get("title")
        if type(source_title) is not str:
            source_title = None
        presentation_title = source_title or "Conversa sem título"
        conversation_id = self._native_id(conversation.get("id"))
        conversation_time = self._source_timestamp(conversation.get("create_time"))
        mapping = conversation.get("mapping") or {}
        if not isinstance(mapping, dict):
            return []

        messages_by_id: dict[str, dict] = {}
        children: dict[str, list[str]] = {}
        parent_map: dict[str, str | None] = {}
        for node_id, node_data in mapping.items():
            if not isinstance(node_data, dict) or node_data.get("message") is None:
                continue
            message = node_data["message"]
            if not isinstance(message, dict):
                continue
            normalized_node_id = str(node_id)
            messages_by_id[normalized_node_id] = message
            parent = node_data.get("parent")
            if parent is None:
                parent_map[normalized_node_id] = None
            else:
                normalized_parent = str(parent)
                children.setdefault(normalized_parent, []).append(normalized_node_id)
                parent_map[normalized_node_id] = normalized_parent

        if not messages_by_id:
            return []
        roots = [node_id for node_id in messages_by_id if parent_map.get(node_id) is None]
        if not roots:
            roots = [next(iter(messages_by_id))]

        def traverse(node_id: str):
            if node_id in messages_by_id:
                yield messages_by_id[node_id]
            for child in children.get(node_id, []):
                yield from traverse(child)

        materials: list[_ChatGPTMaterial] = []
        for root in roots:
            for message in traverse(root):
                content_text = self._extract_text_from_message(message)
                if not content_text:
                    continue
                message_id = self._native_id(message.get("id"))
                author = message.get("author")
                source_role = author.get("role") if isinstance(author, dict) else None
                if type(source_role) is not str:
                    source_role = None
                presentation_role = source_role or "unknown"
                message_time = self._source_timestamp(message.get("create_time"))
                timestamp = message_time or conversation_time
                source_state = {
                    "conversation_id": conversation_id,
                    "conversation_title": source_title,
                    "conversation_create_time": (
                        iso_timestamp(conversation_time) if conversation_time else None
                    ),
                    "message_id": message_id,
                    "message_role": source_role,
                    "message_content": content_text,
                    "message_create_time": (
                        iso_timestamp(message_time) if message_time else None
                    ),
                }
                legacy_source_id = (
                    f"chatgpt:{conversation_id}:{message_id}"
                    if conversation_id is not None and message_id is not None
                    else None
                )
                materials.append(
                    _ChatGPTMaterial(
                        source_state=source_state,
                        raw_text=f"Role: {presentation_role}\nContent: {content_text}",
                        normalized_text=content_text.strip(),
                        timestamp=timestamp,
                        conversation_id=conversation_id,
                        message_id=message_id,
                        legacy_source_id=legacy_source_id,
                        presentation_title=presentation_title,
                        presentation_role=presentation_role,
                    )
                )
        return materials

    def _record_data(
        self,
        material: _ChatGPTMaterial,
        *,
        timestamp: datetime,
        ingestion_timestamp: datetime,
        origin_file: str | None,
    ) -> dict[str, Any]:
        role = material.presentation_role
        title = material.presentation_title
        author_type = "TOOL" if role.lower() == "assistant" else "PERSON"
        author_name = "ChatGPT" if role.lower() == "assistant" else (
            "Caio" if role.lower() == "user" else role
        )
        topic_entity_id = deterministic_uuid(
            "chatgpt-topic", {"source_state": material.source_state, "title": title}
        )
        author_entity_id = deterministic_uuid(
            "chatgpt-author", {"source_state": material.source_state, "role": role}
        )
        event_id = deterministic_uuid(
            "chatgpt-event", {"source_state": material.source_state}
        )
        return {
            "schema_version": "1.1.0",
            "system_status": "active",
            "type": "message",
            "timestamp": iso_timestamp(timestamp),
            "content": {
                "raw_text": material.raw_text,
                "normalized_text": material.normalized_text,
            },
            "entities": [
                {
                    "entity_id": topic_entity_id,
                    "type": "CONCEPT",
                    "name": title,
                    "aliases": [],
                    "attributes": {"conversation_id": material.conversation_id},
                    "mentions": [{"context": material.raw_text}],
                    "confidence": "0.7",
                },
                {
                    "entity_id": author_entity_id,
                    "type": author_type,
                    "name": author_name,
                    "aliases": [],
                    "attributes": {"role": role},
                    "mentions": [{"context": material.raw_text}],
                    "confidence": 1,
                },
            ],
            "events": [
                {
                    "event_id": event_id,
                    "type": "INTERACTION",
                    "start_time": iso_timestamp(timestamp),
                    "participants": [{"entity_id": author_entity_id, "role": role}],
                    "related_entities": [topic_entity_id],
                    "description": f"Mensagem de {role} na conversa '{title}'",
                    "confidence": 1,
                }
            ],
            "relations": [],
            "provenance": {
                "origin_system": "chatgpt",
                "origin_file": origin_file,
                "ingestion_method": "manual_upload",
                "ingestion_timestamp": iso_timestamp(ingestion_timestamp),
                "parser_version": self.PARSER_VERSION,
            },
            "confidence": 1,
        }

    def _legacy_records_from_conversation_list(
        self,
        data: Union[list, dict],
        *,
        source_file: str,
        ingestion_timestamp: datetime,
    ) -> list[CoreRecord]:
        conversations = data if isinstance(data, list) else [data]
        records: list[CoreRecord] = []
        for conversation in conversations:
            if not isinstance(conversation, dict):
                continue
            for material in self._materials_from_conversation(conversation):
                timestamp = material.timestamp or ingestion_timestamp
                legacy_source_id = material.legacy_source_id or (
                    f"chatgpt:{uuid.uuid4()}:{uuid.uuid4()}"
                )
                records.append(
                    CoreRecord.model_validate(
                        {
                            "id": str(uuid.uuid4()),
                            "source": "chatgpt",
                            "source_id": legacy_source_id,
                            **self._record_data(
                                material,
                                timestamp=timestamp,
                                ingestion_timestamp=ingestion_timestamp,
                                origin_file=source_file,
                            ),
                        }
                    )
                )
        return records

    def build_v4_records_from_conversation_list(
        self,
        data: Union[list, dict],
        *,
        ingestion_timestamp: datetime,
    ) -> list[SourceAdapterRecord]:
        """Adapt synthetic or decoded conversation data into V4 source material."""
        conversations = data if isinstance(data, list) else [data]
        adapted: list[SourceAdapterRecord] = []
        for conversation in conversations:
            if not isinstance(conversation, dict):
                continue
            for material in self._materials_from_conversation(conversation):
                if material.timestamp is None:
                    raise ValueError(
                        "ChatGPT V4 material requires a source-derived conversation or message time"
                    )
                native_ids = (
                    material.conversation_id is not None and material.message_id is not None
                )
                identity = (
                    IdentityPolicy(
                        mode=IdentityMode.LOGICAL,
                        source_item_id=stable_id(
                            namespace="chatgpt-message",
                            value={
                                "conversation_id": material.conversation_id,
                                "message_id": material.message_id,
                            },
                        ),
                    )
                    if native_ids
                    else IdentityPolicy(mode=IdentityMode.MULTISET)
                )
                adapted.append(
                    adapter_record(
                        source="chatgpt",
                        parser_version=self.PARSER_VERSION,
                        source_state=material.source_state,
                        identity=identity,
                        record_data=self._record_data(
                            material,
                            timestamp=material.timestamp,
                            ingestion_timestamp=ingestion_timestamp,
                            origin_file=None,
                        ),
                        legacy_source_id=material.legacy_source_id if native_ids else None,
                    )
                )
        return adapted
