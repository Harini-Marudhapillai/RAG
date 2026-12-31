from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

text = """
My name is Rahul.
My email is rahul@gmail.com.
My phone number is 9441111111
"""

results = analyzer.analyze(text=text, language="en")
for result in results:
    print(result.entity_type, result.score)

masked = anonymizer.anonymize(
    text=text,
    analyzer_results=results
)
print(masked.text)