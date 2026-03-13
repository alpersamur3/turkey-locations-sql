"""Türkçe karakter dönüşüm yardımcıları."""


TR_UPPER = {'i': 'İ', 'ı': 'I', 'ğ': 'Ğ', 'ş': 'Ş', 'ç': 'Ç', 'ö': 'Ö', 'ü': 'Ü'}
TR_LOWER = {'I': 'ı', 'İ': 'i', 'Ğ': 'ğ', 'Ş': 'ş', 'Ç': 'ç', 'Ö': 'ö', 'Ü': 'ü'}


def tr_title(s):
    """Türkçe karakterleri doğru şekilde baş harf büyük yapar."""
    result = []
    for word in s.split():
        if not word:
            continue
        cap = TR_UPPER.get(word[0], word[0].upper())
        rest = ''.join(TR_LOWER.get(c, c.lower()) for c in word[1:])
        result.append(cap + rest)
    return ' '.join(result)
