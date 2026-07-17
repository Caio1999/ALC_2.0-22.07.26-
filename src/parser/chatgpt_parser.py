import os
import json
import zipfile
import uuid
import io
from datetime import datetime, timezone
from typing import List, Optional, Union
from src.parser.base import BaseParser
from src.core.schema_models import CoreRecord, Content, Provenance, Entity, Mention, Event, Participant

class ChatGPTParser(BaseParser):
    """Parser para export do OpenAI Privacy Center (ZIP com ZIPs internos)."""

    def parse(self, path: str) -> List[CoreRecord]:
        records = []
        if not zipfile.is_zipfile(path):
            print(f"Arquivo não é um ZIP válido: {path}")
            return []

        with zipfile.ZipFile(path, 'r') as zf:
            for name in zf.namelist():
                if not name.lower().endswith('.zip'):
                    continue
                if 'conversations' not in name.lower():
                    continue
                with zf.open(name) as inner_zip_file:
                    inner_zip_data = inner_zip_file.read()
                    with zipfile.ZipFile(io.BytesIO(inner_zip_data), 'r') as inner_zf:
                        for inner_name in inner_zf.namelist():
                            if not inner_name.endswith('.json'):
                                continue
                            if not inner_name.startswith('conversations-'):
                                continue
                            with inner_zf.open(inner_name) as json_file:
                                try:
                                    data = json.load(json_file)
                                    source_path = f"{name}!{inner_name}"
                                    conv_records = self._parse_conversation_list(data, source_path)
                                    records.extend(conv_records)
                                except json.JSONDecodeError:
                                    print(f"Ignorando JSON inválido: {inner_name}")
                                    continue
        return records

    def _parse_conversation_list(self, data: Union[list, dict], source_file: str) -> List[CoreRecord]:
        records = []
        if isinstance(data, list):
            for item in data:
                records.extend(self._parse_single_conversation(item, source_file))
        elif isinstance(data, dict):
            records.extend(self._parse_single_conversation(data, source_file))
        return records

    def _extract_text_from_message(self, msg: dict) -> str:
        """Extrai o texto de uma mensagem, lidando com diferentes estruturas."""
        content = msg.get('content')
        if not content:
            return ''
        if isinstance(content, str):
            return content
        if isinstance(content, dict):
            # Tenta 'parts' (lista) ou 'text'
            parts = content.get('parts')
            if parts and isinstance(parts, list):
                for p in parts:
                    if p and isinstance(p, str):
                        return p
            text = content.get('text')
            if text and isinstance(text, str):
                return text
            # Se ainda não encontrou, serializa o dict
            return json.dumps(content, ensure_ascii=False)
        return str(content)

    def _parse_single_conversation(self, conv: dict, source_file: str) -> List[CoreRecord]:
        records = []
        title = conv.get('title', 'Conversa sem título')
        conversation_id = conv.get('id', str(uuid.uuid4()))
        created_at_val = conv.get('create_time', None)

        # Lida com o timestamp Unix (float/int) ou string ISO da OpenAI
        try:
            if isinstance(created_at_val, (int, float)):
                conv_timestamp = datetime.fromtimestamp(created_at_val, tz=timezone.utc)
            elif isinstance(created_at_val, str):
                conv_timestamp = datetime.fromisoformat(created_at_val.replace('Z', '+00:00'))
            else:
                conv_timestamp = datetime.now(timezone.utc)
        except Exception:
            conv_timestamp = datetime.now(timezone.utc)

        mapping = conv.get('mapping', {})
        if not mapping:
            return records

        # Coletar nós com mensagens
        messages_by_id = {}
        children = {}
        parent_map = {}

        for node_id, node_data in mapping.items():
            if 'message' in node_data and node_data['message'] is not None:
                msg = node_data['message']
                messages_by_id[node_id] = msg
                parent = node_data.get('parent')
                if parent:
                    children.setdefault(parent, []).append(node_id)
                    parent_map[node_id] = parent
                else:
                    parent_map[node_id] = None

        if not messages_by_id:
            return records

        # Encontrar raízes (nós sem pai que estão em messages_by_id)
        root_nodes = [node_id for node_id in messages_by_id.keys() if parent_map.get(node_id) is None]

        if not root_nodes:
            # Se não houver raiz, pega o primeiro
            root_nodes = [list(messages_by_id.keys())[0]]

        # Percorrer a árvore em ordem (DFS)
        def traverse(node_id):
            if node_id in messages_by_id:
                yield messages_by_id[node_id]
            for child_id in children.get(node_id, []):
                yield from traverse(child_id)

        ordered_messages = []
        for root in root_nodes:
            for msg in traverse(root):
                ordered_messages.append(msg)

        for idx, msg in enumerate(ordered_messages):
            msg_id = msg.get('id', str(uuid.uuid4()))
            role = msg.get('author', {}).get('role', 'unknown')

            content_text = self._extract_text_from_message(msg)
            if not content_text:
                continue

            msg_time = msg.get('create_time', None)
            if msg_time:
                try:
                    if isinstance(msg_time, (int, float)):
                        msg_timestamp = datetime.fromtimestamp(msg_time, tz=timezone.utc)
                    elif isinstance(msg_time, str):
                        msg_timestamp = datetime.fromisoformat(msg_time.replace('Z', '+00:00'))
                    else:
                        msg_timestamp = conv_timestamp
                except Exception:
                    msg_timestamp = conv_timestamp
            else:
                msg_timestamp = conv_timestamp

            raw_text = f"Role: {role}\nContent: {content_text}"
            normalized_text = content_text.strip()

            provenance = Provenance(
                origin_system="chatgpt",
                origin_file=source_file,
                ingestion_method="manual_upload",
                ingestion_timestamp=datetime.now(timezone.utc),
                parser_version="1.0.1" # Versão incrementada para refletir a correção do bug
            )

            entity_type = "PERSON"
            entity_name = role
            if role.lower() == 'assistant':
                entity_type = "TOOL"
                entity_name = "ChatGPT"
            elif role.lower() == 'user':
                entity_name = "Caio"

            topic_entity = Entity(
                entity_id=str(uuid.uuid4()),
                type="CONCEPT",
                name=title,
                aliases=[],
                attributes={"conversation_id": conversation_id},
                mentions=[Mention(context=raw_text)],
                confidence=0.7
            )

            author_entity = Entity(
                entity_id=str(uuid.uuid4()),
                type=entity_type,
                name=entity_name,
                aliases=[],
                attributes={"role": role},
                mentions=[Mention(context=raw_text)],
                confidence=1.0
            )

            event = Event(
                event_id=str(uuid.uuid4()),
                type="INTERACTION",
                start_time=msg_timestamp,
                participants=[Participant(entity_id=author_entity.entity_id, role=role)],
                related_entities=[topic_entity.entity_id],
                description=f"Mensagem de {role} na conversa '{title}'",
                confidence=1.0
            )

            source_id = f"chatgpt:{conversation_id}:{msg_id}"

            record = CoreRecord(
                id=str(uuid.uuid4()),
                type="message",
                source="chatgpt",
                source_id=source_id,
                timestamp=msg_timestamp,
                content=Content(raw_text=raw_text, normalized_text=normalized_text),
                entities=[topic_entity, author_entity],
                events=[event],
                provenance=provenance,
                confidence=1.0,
                system_status="active",
                version=1
            )
            records.append(record)

        return records
