from time import perf_counter

from natasha import NewsEmbedding, NewsNERTagger


class NatashaClient:
    def __init__(self):
        self.embedding = NewsEmbedding()

        self.tagger = NewsNERTagger(
            self.embedding
        )

    def extract(self, text):
        start = perf_counter()

        markup = self.tagger(text)

        entities = [
            {
                "text": text[span.start:span.stop],
                "label": span.type,
                "start": span.start,
                "end": span.stop,
            }
            for span in markup.spans
        ]

        latency = perf_counter() - start

        return {
            "entities": entities,
            "rejected_entities": [],
            "model": "natasha-news-ner",
            "latency": round(latency, 6),
            "processed": True,
            "finish_reason": "stop",
        }