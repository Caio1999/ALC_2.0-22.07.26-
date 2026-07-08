import pandas as pd
import uuid
import hashlib
import re
from datetime import datetime
from typing import List, Optional
from src.parser.base import BaseParser
from src.core.schema_models import CoreRecord, Content, Provenance, Entity, Mention

class DaylioParser(BaseParser):
    # Colunas esperadas (mapeamento flexível)
    DATE_KEYWORDS = ['date', 'full_date', 'day', 'data']
    MOOD_KEYWORDS = ['mood', 'mood_score', 'humor']
    NOTE_KEYWORDS = ['note', 'notes', 'text', 'comment', 'observacao']

    def _find_column(self, df: pd.DataFrame, keywords: List[str]) -> Optional[str]:
        """Encontra a primeira coluna cujo nome contenha alguma das keywords (case insensitive)."""
        df_cols_lower = {col.lower(): col for col in df.columns}
        for kw in keywords:
            for col_lower, col_orig in df_cols_lower.items():
                if kw in col_lower:
                    return col_orig
        return None

    def _normalize_text(self, text: str) -> str:
        """Limpeza básica: remove espaços extras, quebras de linha duplicadas, padroniza."""
        if not isinstance(text, str):
            text = str(text)
        # Remove múltiplos espaços e quebras de linha
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _build_source_id(self, row: dict, raw_text: str) -> str:
        """Gera um ID único baseado no hash do conteúdo da linha."""
        content_hash = hashlib.md5(raw_text.encode('utf-8')).hexdigest()
        # Inclui a data se disponível, para legibilidade
        date_val = row.get('date', '')
        return f"daylio:{date_val}:{content_hash[:8]}"

    def parse(self, path: str) -> List[CoreRecord]:
        try:
            df = pd.read_csv(path)
        except Exception as e:
            # Se não conseguir ler, retorna lista vazia (log seria melhor, mas por enquanto)
            return []

        if df.empty:
            return []

        # Descobre colunas dinamicamente
        date_col = self._find_column(df, self.DATE_KEYWORDS)
        mood_col = self._find_column(df, self.MOOD_KEYWORDS)
        note_col = self._find_column(df, self.NOTE_KEYWORDS)

        # Colunas que não são data/mood/note → consideramos atividades
        reserved_cols = {date_col, mood_col, note_col}
        activity_cols = [col for col in df.columns if col not in reserved_cols and col is not None]

        records = []

        for idx, row in df.iterrows():
            raw_parts = []

            # Data
            date_str = ''
            if date_col and pd.notna(row.get(date_col)):
                date_str = str(row[date_col])
                raw_parts.append(f"Date: {date_str}")

            # Humor
            mood_val = ''
            if mood_col and pd.notna(row.get(mood_col)):
                mood_val = str(row[mood_col])
                raw_parts.append(f"Mood: {mood_val}")

            # Nota
            note_val = ''
            if note_col and pd.notna(row.get(note_col)):
                note_val = str(row[note_col])
                raw_parts.append(f"Note: {note_val}")

            # Atividades (apenas as que têm valor não vazio)
            activities = []
            for col in activity_cols:
                val = row.get(col)
                if pd.notna(val) and str(val).strip() != '':
                    act = str(val).strip()
                    activities.append(act)
                    raw_parts.append(f"Activity: {act}")

            # Texto bruto e normalizado
            raw_text = "\n".join(raw_parts)
            normalized_text = self._normalize_text(raw_text)

            # Timestamp
            timestamp = None
            system_status = "active"
            if date_col and date_str:
                try:
                    # Tenta converter vários formatos comuns
                    timestamp = pd.to_datetime(date_str)
                except Exception:
                    # Se falhar, marca como quarantine e usa agora
                    timestamp = datetime.now()
                    system_status = "quarantine"
            else:
                timestamp = datetime.now()
                system_status = "quarantine"

            # Cria entidades para cada atividade
            entities = []
            for act in activities:
                entity_id = str(uuid.uuid4())
                entities.append(Entity(
                    entity_id=entity_id,
                    type="BEHAVIOR",  # adequado para atividades do Daylio
                    name=act,
                    aliases=[],
                    attributes={"source": "daylio"},
                    mentions=[Mention(context=raw_text)],
                    confidence=1.0
                ))

            # Proveniência
            provenance = Provenance(
                origin_system="daylio",
                origin_file=path,
                ingestion_method="manual_upload",
                ingestion_timestamp=datetime.now(),
                parser_version="0.2.0"  # versão melhorada
            )

            # Source ID robusto
            source_id = self._build_source_id(row.to_dict(), raw_text)

            record = CoreRecord(
                id=str(uuid.uuid4()),
                type="observation",
                source="daylio",
                source_id=source_id,
                timestamp=timestamp,
                content=Content(raw_text=raw_text, normalized_text=normalized_text),
                entities=entities,
                provenance=provenance,
                confidence=1.0 if system_status == "active" else 0.5,
                system_status=system_status,  # "active" ou "quarantine"
                version=1
            )
            records.append(record)

        return records