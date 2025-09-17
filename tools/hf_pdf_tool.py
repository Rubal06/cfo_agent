from transformers import pipeline

class HFPDFTool:
    def __init__(self):
        # Use a free summarization model
        self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

    def run(self, text: str):
        # Summarize or extract metrics from text
        summary = self.summarizer(text, max_length=200, min_length=50, do_sample=False)
        return summary[0]["summary_text"]
