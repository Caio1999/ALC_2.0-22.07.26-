import pandas as pd
import uuid
from datetime import datetime
from typing import List
from src.parser.base import BaseParser
from src.core.schema_models import CoreRecord, Content, Provenance

class DaylioParser(BaseParser):
    def parse(self, path: str) -> List[CoreRecord]:
        df = pd.read_csv(path)
        records = []

        # Identifica colunas típicas do Daylio
        known_cols = {'date', 'mood', 'note', 'year', 'month', 'day', 'weekday'}
        activity_cols = [col for col in df.columns if col not in known_cols]

        for _, row in df.iterrows():
            date_str = row.get('date', '')
            mood = row.get('mood', '')
            note = row.get('note', '')

            # Lista todas as atividades marcadas (colunas com valor não vazio)
            activities = []
            for col in activity_cols:
                val = row.get(col)
                if pd.notna(val) and str(val).strip() != '':
                    activities.append(str(val).strip())

            # Texto bruto + normalizado (mesmo conteúdo para começo)
            raw_text = f"Date: {date_str}\nMood: {mood}\nActivities: {', '.join(activities)}\nNote: {note}"
            normalized_text = raw_text  # simplificação inicial

            # Timestamp
            try:
                timestamp = pd.to_datetime(date_str)
            except Exception:
                timestamp = datetime.now()

            # Proveniência
            provenance = Provenance(
                origin_system="daylio",
                origin_file=path,
                ingestion_method="manual_upload",
                ingestion_timestamp=datetime.now(),
                parser_version="0.1.0"
            )

            record = CoreRecord(
                id=str(uuid.uuid4()),
                type="observation",
                source="daylio",
                source_id=f"{path}:{date_str}",  # identificador único por linha
                timestamp=timestamp,
                content=Content(raw_text=raw_text, normalized_text=normalized_text),
                provenance=provenance,
                confidence=1.0,
                version=1
            )
            records.append(record)

        return records