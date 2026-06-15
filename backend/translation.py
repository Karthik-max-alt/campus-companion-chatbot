# translation.py (Simplified and Corrected)

from deep_translator import GoogleTranslator

def translate_text(text, target, source='auto'):
    """
    Translates text using Google Translator. This is more reliable and
    supports all the languages we need.
    """
    # We remove the complex offline models and use a single, powerful translator.
    try:
        # If the input text is empty or just whitespace, return it as is.
        if not text or not text.strip():
            return text
            
        return GoogleTranslator(source=source, target=target).translate(text)
    except Exception as e:
        print(f"Error during translation: {e}")
        # If translation fails for any reason, return the original text.
        return text

if __name__ == '__main__':
    # Test cases to ensure it works
    text_hi = "प्रवेश के लिए आवेदन कैसे करें?"
    translated_en = translate_text(text_hi, target="en", source="hi")
    print(f"'{text_hi}' -> '{translated_en}'")

    text_en = "Admission forms are available on the college website."
    translated_hi = translate_text(text_en, target="hi", source="en")
    print(f"'{text_en}' -> '{translated_hi}'")