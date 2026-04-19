"""
Day 066 Solution: Advanced API Internationalization
Demonstrates sophisticated i18n patterns and multi-language support.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

app = FastAPI(
    title="Advanced API Internationalization",
    description="Sophisticated i18n patterns and multi-language support demonstration",
    version="1.0.0"
)

# Enums
class Language(str, Enum):
    ENGLISH = "en"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    CHINESE = "zh"
    JAPANESE = "ja"
    ARABIC = "ar"

class TranslationType(str, Enum):
    STATIC = "static"
    DYNAMIC = "dynamic"
    PLURAL = "plural"
    CONTEXT = "context"

class NumberFormat(str, Enum):
    DECIMAL = "decimal"
    CURRENCY = "currency"
    PERCENTAGE = "percentage"
    SCIENTIFIC = "scientific"

class DateFormat(str, Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"
    FULL = "full"

# Models
class Translation(BaseModel):
    id: str
    key: str
    language: Language
    value: str
    context: Optional[str] = None
    plural_form: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class LocaleConfig(BaseModel):
    language: Language
    region: Optional[str] = None
    currency: Optional[str] = None
    timezone: Optional[str] = None
    number_format: NumberFormat = NumberFormat.DECIMAL
    date_format: DateFormat = DateFormat.MEDIUM
    text_direction: str = "ltr"  # ltr or rtl

class LocalizedContent(BaseModel):
    key: str
    translations: Dict[Language, str]
    context: Optional[str] = None
    plural_rules: Optional[Dict[str, str]] = None

class FormattedResponse(BaseModel):
    original_value: Any
    formatted_value: str
    locale: LocaleConfig
    format_type: str

# Internationalization Manager
class InternationalizationManager:
    def __init__(self):
        self.translations = {}
        self.locale_configs = {}
        self.supported_languages = list(Language)
        self.default_language = Language.ENGLISH
        self.next_translation_id = 1
    
    def add_translation(self, key: str, language: Language, value: str,
                      context: str = None, plural_form: str = None) -> str:
        """Add translation"""
        translation_id = f"trans_{self.next_translation_id:06d}"
        self.next_translation_id += 1
        
        translation = Translation(
            id=translation_id,
            key=key,
            language=language,
            value=value,
            context=context,
            plural_form=plural_form
        )
        
        self.translations[translation_id] = translation
        return translation_id
    
    def get_translation(self, key: str, language: Language,
                      context: str = None, count: int = None) -> str:
        """Get translation with optional context and pluralization"""
        
        # Find matching translations
        matching_translations = [
            t for t in self.translations.values()
            if t.key == key and t.language == language
        ]
        
        # Filter by context if provided
        if context:
            matching_translations = [
                t for t in matching_translations
                if t.context == context
            ]
        
        # Handle pluralization
        if count is not None and count != 1:
            plural_form = self._get_plural_form(language, count)
            plural_translations = [
                t for t in matching_translations
                if t.plural_form == plural_form
            ]
            if plural_translations:
                return plural_translations[0].value
        
        # Return first matching translation
        if matching_translations:
            return matching_translations[0].value
        
        # Fallback to default language
        if language != self.default_language:
            return self.get_translation(key, self.default_language, context, count)
        
        # Return key if no translation found
        return key
    
    def _get_plural_form(self, language: Language, count: int) -> str:
        """Get plural form for language and count"""
        # Simplified plural rules
        if language in [Language.ENGLISH, Language.GERMAN, Language.FRENCH, Language.SPANISH]:
            return "plural" if count != 1 else "singular"
        elif language == Language.CHINESE:
            return "other"  # Chinese doesn't have plural forms
        elif language == Language.ARABIC:
            # Arabic has complex plural rules (simplified)
            if count == 0:
                return "zero"
            elif count == 1:
                return "singular"
            elif count == 2:
                return "dual"
            else:
                return "plural"
        else:
            return "other"
    
    def add_locale_config(self, language: Language, region: str = None,
                        currency: str = None, timezone: str = None,
                        number_format: NumberFormat = NumberFormat.DECIMAL,
                        date_format: DateFormat = DateFormat.MEDIUM) -> str:
        """Add locale configuration"""
        config_id = f"{language.value}_{region or 'default'}"
        
        locale_config = LocaleConfig(
            language=language,
            region=region,
            currency=currency,
            timezone=timezone,
            number_format=number_format,
            date_format=date_format,
            text_direction="rtl" if language == Language.ARABIC else "ltr"
        )
        
        self.locale_configs[config_id] = locale_config
        return config_id
    
    def get_locale_config(self, language: Language, region: str = None) -> LocaleConfig:
        """Get locale configuration"""
        config_id = f"{language.value}_{region or 'default'}"
        
        if config_id in self.locale_configs:
            return self.locale_configs[config_id]
        
        # Return default config for language
        return LocaleConfig(
            language=language,
            region=region,
            text_direction="rtl" if language == Language.ARABIC else "ltr"
        )
    
    def format_number(self, value: float, locale: LocaleConfig,
                    format_type: NumberFormat = NumberFormat.DECIMAL) -> FormattedResponse:
        """Format number according to locale"""
        
        if format_type == NumberFormat.CURRENCY:
            formatted = self._format_currency(value, locale)
        elif format_type == NumberFormat.PERCENTAGE:
            formatted = self._format_percentage(value, locale)
        elif format_type == NumberFormat.SCIENTIFIC:
            formatted = self._format_scientific(value, locale)
        else:
            formatted = self._format_decimal(value, locale)
        
        return FormattedResponse(
            original_value=value,
            formatted_value=formatted,
            locale=locale,
            format_type=format_type.value
        )
    
    def _format_decimal(self, value: float, locale: LocaleConfig) -> str:
        """Format decimal number"""
        # Simplified formatting based on language
        if locale.language in [Language.ENGLISH]:
            return f"{value:,.2f}"
        elif locale.language in [Language.GERMAN]:
            return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        elif locale.language in [Language.FRENCH, Language.SPANISH]:
            return f"{value:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ",")
        else:
            return f"{value:.2f}"
    
    def _format_currency(self, value: float, locale: LocaleConfig) -> str:
        """Format currency"""
        currency_symbol = locale.currency or "USD"
        
        if locale.language in [Language.ENGLISH]:
            return f"{currency_symbol}{value:,.2f}"
        elif locale.language in [Language.GERMAN]:
            return f"{value:,.2f} {currency_symbol}".replace(",", "X").replace(".", ",").replace("X", ".")
        elif locale.language in [Language.FRENCH]:
            return f"{value:,.2f} {currency_symbol}".replace(",", " ").replace(".", ",").replace(" ", ",")
        else:
            return f"{currency_symbol} {value:.2f}"
    
    def _format_percentage(self, value: float, locale: LocaleConfig) -> str:
        """Format percentage"""
        if locale.language in [Language.ENGLISH]:
            return f"{value:.1%}"
        elif locale.language in [Language.GERMAN]:
            return f"{value:.1%}".replace(".", ",")
        else:
            return f"{value:.1%}"
    
    def _format_scientific(self, value: float, locale: LocaleConfig) -> str:
        """Format scientific notation"""
        if locale.language in [Language.ENGLISH]:
            return f"{value:.2e}"
        elif locale.language in [Language.GERMAN]:
            return f"{value:.2e}".replace(".", ",")
        else:
            return f"{value:.2e}"
    
    def format_date(self, date: datetime, locale: LocaleConfig,
                  format_type: DateFormat = DateFormat.MEDIUM) -> str:
        """Format date according to locale"""
        
        if format_type == DateFormat.SHORT:
            if locale.language in [Language.ENGLISH]:
                return date.strftime("%m/%d/%Y")
            elif locale.language in [Language.GERMAN]:
                return date.strftime("%d.%m.%Y")
            else:
                return date.strftime("%d/%m/%Y")
        
        elif format_type == DateFormat.MEDIUM:
            if locale.language in [Language.ENGLISH]:
                return date.strftime("%b %d, %Y")
            elif locale.language in [Language.GERMAN]:
                return date.strftime("%d. %b %Y")
            else:
                return date.strftime("%d %b %Y")
        
        elif format_type == DateFormat.LONG:
            if locale.language in [Language.ENGLISH]:
                return date.strftime("%B %d, %Y")
            elif locale.language in [Language.GERMAN]:
                return date.strftime("%d. %B %Y")
            else:
                return date.strftime("%d %B %Y")
        
        else:  # FULL
            if locale.language in [Language.ENGLISH]:
                return date.strftime("%A, %B %d, %Y")
            elif locale.language in [Language.GERMAN]:
                return date.strftime("%A, %d. %B %Y")
            else:
                return date.strftime("%A, %d %B %Y")
    
    def get_supported_languages(self) -> List[Dict[str, Any]]:
        """Get list of supported languages"""
        return [
            {
                "code": lang.value,
                "name": self._get_language_name(lang),
                "native_name": self._get_native_language_name(lang),
                "is_rtl": lang == Language.ARABIC
            }
            for lang in self.supported_languages
        ]
    
    def _get_language_name(self, language: Language) -> str:
        """Get English name of language"""
        names = {
            Language.ENGLISH: "English",
            Language.SPANISH: "Spanish",
            Language.FRENCH: "French",
            Language.GERMAN: "German",
            Language.CHINESE: "Chinese",
            Language.JAPANESE: "Japanese",
            Language.ARABIC: "Arabic"
        }
        return names.get(language, language.value)
    
    def _get_native_language_name(self, language: Language) -> str:
        """Get native name of language"""
        names = {
            Language.ENGLISH: "English",
            Language.SPANISH: "Español",
            Language.FRENCH: "Français",
            Language.GERMAN: "Deutsch",
            Language.CHINESE: "中文",
            Language.JAPANESE: "日本語",
            Language.ARABIC: "العربية"
        }
        return names.get(language, language.value)
    
    def get_i18n_statistics(self) -> Dict[str, Any]:
        """Get internationalization statistics"""
        total_translations = len(self.translations)
        
        # Count by language
        language_counts = {}
        for translation in self.translations.values():
            lang = translation.language.value
            language_counts[lang] = language_counts.get(lang, 0) + 1
        
        # Count by context
        context_counts = {}
        for translation in self.translations.values():
            context = translation.context or "no_context"
            context_counts[context] = context_counts.get(context, 0) + 1
        
        return {
            "total_translations": total_translations,
            "supported_languages": len(self.supported_languages),
            "language_distribution": language_counts,
            "context_distribution": context_counts,
            "locale_configs": len(self.locale_configs),
            "default_language": self.default_language.value
        }

# Initialize i18n manager
i18n_manager = InternationalizationManager()

# Add sample translations
sample_translations = [
    # English
    ("welcome", Language.ENGLISH, "Welcome to our application!"),
    ("goodbye", Language.ENGLISH, "Goodbye!"),
    ("user_count", Language.ENGLISH, "You have {count} users", None, "singular"),
    ("user_count", Language.ENGLISH, "You have {count} users", None, "plural"),
    ("button.save", Language.ENGLISH, "Save", "button"),
    ("button.cancel", Language.ENGLISH, "Cancel", "button"),
    
    # Spanish
    ("welcome", Language.SPANISH, "¡Bienvenido a nuestra aplicación!"),
    ("goodbye", Language.SPANISH, "¡Adiós!"),
    ("user_count", Language.SPANISH, "Tienes {count} usuario", None, "singular"),
    ("user_count", Language.SPANISH, "Tienes {count} usuarios", None, "plural"),
    ("button.save", Language.SPANISH, "Guardar", "button"),
    ("button.cancel", Language.SPANISH, "Cancelar", "button"),
    
    # French
    ("welcome", Language.FRENCH, "Bienvenue dans notre application!"),
    ("goodbye", Language.FRENCH, "Au revoir!"),
    ("user_count", Language.FRENCH, "Vous avez {count} utilisateur", None, "singular"),
    ("user_count", Language.FRENCH, "Vous avez {count} utilisateurs", None, "plural"),
    ("button.save", Language.FRENCH, "Enregistrer", "button"),
    ("button.cancel", Language.FRENCH, "Annuler", "button"),
    
    # German
    ("welcome", Language.GERMAN, "Willkommen in unserer Anwendung!"),
    ("goodbye", Language.GERMAN, "Auf Wiedersehen!"),
    ("user_count", Language.GERMAN, "Sie haben {count} Benutzer", None, "singular"),
    ("user_count", Language.GERMAN, "Sie haben {count} Benutzer", None, "plural"),
    ("button.save", Language.GERMAN, "Speichern", "button"),
    ("button.cancel", Language.GERMAN, "Abbrechen", "button"),
    
    # Arabic
    ("welcome", Language.ARABIC, "مرحبا بك في تطبيقنا!"),
    ("goodbye", Language.ARABIC, "وداعا!"),
    ("button.save", Language.ARABIC, "حفظ", "button"),
    ("button.cancel", Language.ARABIC, "إلغاء", "button"),
]

for key, lang, value, *args in sample_translations:
    context = args[0] if len(args) > 0 else None
    plural_form = args[1] if len(args) > 1 else None
    i18n_manager.add_translation(key, lang, value, context, plural_form)

# Add sample locale configs
i18n_manager.add_locale_config(Language.ENGLISH, "US", "USD", "America/New_York")
i18n_manager.add_locale_config(Language.SPANISH, "ES", "EUR", "Europe/Madrid")
i18n_manager.add_locale_config(Language.FRENCH, "FR", "EUR", "Europe/Paris")
i18n_manager.add_locale_config(Language.GERMAN, "DE", "EUR", "Europe/Berlin")
i18n_manager.add_locale_config(Language.ARABIC, "SA", "SAR", "Asia/Riyadh")

# API Endpoints
@app.get("/i18n/languages")
async def get_supported_languages():
    """Get supported languages"""
    return {"languages": i18n_manager.get_supported_languages()}

@app.get("/i18n/translations/{language}")
async def get_translations(language: Language):
    """Get all translations for a language"""
    translations = [
        t for t in i18n_manager.translations.values()
        if t.language == language
    ]
    return {"language": language.value, "translations": [t.dict() for t in translations]}

@app.get("/i18n/translate/{key}")
async def translate_key(key: str, language: Language, context: str = None, count: int = None):
    """Translate a key"""
    translation = i18n_manager.get_translation(key, language, context, count)
    return {
        "key": key,
        "language": language.value,
        "translation": translation,
        "context": context,
        "count": count
    }

@app.post("/i18n/translations")
async def add_translation(key: str, language: Language, value: str,
                      context: str = None, plural_form: str = None):
    """Add new translation"""
    translation_id = i18n_manager.add_translation(key, language, value, context, plural_form)
    return {"translation_id": translation_id, "message": "Translation added successfully"}

@app.post("/i18n/locale-configs")
async def add_locale_config(language: Language, region: str = None,
                        currency: str = None, timezone: str = None,
                        number_format: NumberFormat = NumberFormat.DECIMAL,
                        date_format: DateFormat = DateFormat.MEDIUM):
    """Add locale configuration"""
    config_id = i18n_manager.add_locale_config(
        language, region, currency, timezone, number_format, date_format
    )
    return {"config_id": config_id, "message": "Locale configuration added successfully"}

@app.get("/i18n/locale-configs/{language}")
async def get_locale_config(language: Language, region: str = None):
    """Get locale configuration"""
    config = i18n_manager.get_locale_config(language, region)
    return config.dict()

@app.post("/i18n/format/number")
async def format_number(value: float, language: Language, region: str = None,
                     format_type: NumberFormat = NumberFormat.DECIMAL):
    """Format number according to locale"""
    locale = i18n_manager.get_locale_config(language, region)
    formatted = i18n_manager.format_number(value, locale, format_type)
    return formatted.dict()

@app.post("/i18n/format/date")
async def format_date(date: datetime, language: Language, region: str = None,
                  format_type: DateFormat = DateFormat.MEDIUM):
    """Format date according to locale"""
    locale = i18n_manager.get_locale_config(language, region)
    formatted_date = i18n_manager.format_date(date, locale, format_type)
    return {
        "original_date": date,
        "formatted_date": formatted_date,
        "locale": locale.dict(),
        "format_type": format_type.value
    }

@app.get("/i18n/statistics")
async def get_i18n_statistics():
    """Get internationalization statistics"""
    return i18n_manager.get_i18n_statistics()

# Demo endpoints
@app.post("/demo/multi-language-response")
async def multi_language_response():
    """Demonstrate multi-language response"""
    
    languages = [Language.ENGLISH, Language.SPANISH, Language.FRENCH, Language.GERMAN, Language.ARABIC]
    
    response = {}
    for language in languages:
        locale = i18n_manager.get_locale_config(language)
        
        response[language.value] = {
            "welcome": i18n_manager.get_translation("welcome", language),
            "goodbye": i18n_manager.get_translation("goodbye", language),
            "save_button": i18n_manager.get_translation("button.save", language, "button"),
            "cancel_button": i18n_manager.get_translation("button.cancel", language, "button"),
            "user_count_singular": i18n_manager.get_translation("user_count", language, None, 1),
            "user_count_plural": i18n_manager.get_translation("user_count", language, None, 5),
            "formatted_number": i18n_manager.format_number(1234.56, locale).formatted_value,
            "formatted_currency": i18n_manager.format_number(1234.56, locale, NumberFormat.CURRENCY).formatted_value,
            "formatted_date": i18n_manager.format_date(datetime.now(), locale),
            "text_direction": locale.text_direction
        }
    
    return {
        "message": "Multi-language response demonstration",
        "languages": response
    }

@app.post("/demo/pluralization-examples")
async def pluralization_examples():
    """Demonstrate pluralization rules"""
    
    test_counts = [0, 1, 2, 5, 10, 100]
    languages = [Language.ENGLISH, Language.ARABIC, Language.CHINESE]
    
    results = {}
    
    for language in languages:
        language_results = []
        
        for count in test_counts:
            translation = i18n_manager.get_translation("user_count", language, None, count)
            language_results.append({
                "count": count,
                "translation": translation,
                "plural_form": i18n_manager._get_plural_form(language, count)
            })
        
        results[language.value] = language_results
    
    return {
        "message": "Pluralization examples",
        "test_counts": test_counts,
        "results": results
    }

@app.post("/demo/context-aware-translation")
async def context_aware_translation():
    """Demonstrate context-aware translations"""
    
    contexts = ["button", "menu", "title", "error"]
    
    # Add context-specific translations
    context_translations = [
        ("save", Language.ENGLISH, "Save", "button"),
        ("save", Language.ENGLISH, "Save File", "menu"),
        ("save", Language.ENGLISH, "Document Saved", "title"),
        ("save", Language.SPANISH, "Guardar", "button"),
        ("save", Language.SPANISH, "Guardar Archivo", "menu"),
        ("save", Language.SPANISH, "Documento Guardado", "title"),
    ]
    
    for key, lang, value, context in context_translations:
        i18n_manager.add_translation(key, lang, value, context)
    
    results = {}
    for context in contexts:
        context_results = {}
        
        for language in [Language.ENGLISH, Language.SPANISH]:
            translation = i18n_manager.get_translation("save", language, context)
            context_results[language.value] = translation
        
        results[context] = context_results
    
    return {
        "message": "Context-aware translation demonstration",
        "contexts": results
    }

@app.post("/demo/formatting-showcase")
async def formatting_showcase():
    """Demonstrate number and date formatting"""
    
    test_values = {
        "numbers": [1234.56, 0.99, 1000000, -456.78],
        "dates": [
            datetime(2023, 12, 25),
            datetime(2023, 1, 1),
            datetime.now()
        ]
    }
    
    languages = [Language.ENGLISH, Language.GERMAN, Language.FRENCH, Language.ARABIC]
    
    results = {}
    
    for language in languages:
        locale = i18n_manager.get_locale_config(language)
        
        language_results = {
            "decimal_format": [],
            "currency_format": [],
            "percentage_format": [],
            "date_formats": {}
        }
        
        # Format numbers
        for number in test_values["numbers"]:
            language_results["decimal_format"].append(
                i18n_manager.format_number(number, locale).formatted_value
            )
            language_results["currency_format"].append(
                i18n_manager.format_number(number, locale, NumberFormat.CURRENCY).formatted_value
            )
            language_results["percentage_format"].append(
                i18n_manager.format_number(number / 100, locale, NumberFormat.PERCENTAGE).formatted_value
            )
        
        # Format dates
        for date in test_values["dates"]:
            language_results["date_formats"][date.strftime("%Y-%m-%d")] = {
                "short": i18n_manager.format_date(date, locale, DateFormat.SHORT),
                "medium": i18n_manager.format_date(date, locale, DateFormat.MEDIUM),
                "long": i18n_manager.format_date(date, locale, DateFormat.LONG),
                "full": i18n_manager.format_date(date, locale, DateFormat.FULL)
            }
        
        results[language.value] = language_results
    
    return {
        "message": "Formatting showcase",
        "test_values": test_values,
        "results": results
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Internationalization",
        "languages": [lang.value for lang in Language],
        "translation_types": [t.value for t in TranslationType],
        "number_formats": [f.value for f in NumberFormat],
        "date_formats": [f.value for f in DateFormat],
        "endpoints": {
            "languages": "GET /i18n/languages",
            "translations": {
                "get": "GET /i18n/translations/{language}",
                "add": "POST /i18n/translations",
                "translate": "GET /i18n/translate/{key}"
            },
            "locale_configs": {
                "get": "GET /i18n/locale-configs/{language}",
                "add": "POST /i18n/locale-configs"
            },
            "formatting": {
                "format_number": "POST /i18n/format/number",
                "format_date": "POST /i18n/format/date"
            },
            "statistics": "GET /i18n/statistics"
        },
        "demo": {
            "multi_language": "/demo/multi-language-response",
            "pluralization": "/demo/pluralization-examples",
            "context_aware": "/demo/context-aware-translation",
            "formatting": "/demo/formatting-showcase"
        },
        "features": [
            "Multi-language support",
            "Context-aware translations",
            "Pluralization rules",
            "Number formatting",
            "Currency formatting",
            "Date formatting",
            "RTL language support",
            "Locale configurations"
        ],
        "i18n_concepts": {
            "localization": "Adapting content for specific regions",
            "internationalization": "Designing for multiple languages",
            "pluralization": "Handling different plural forms",
            "context": "Context-dependent translations",
            "locale": "Language and regional settings"
        },
        "supported_features": {
            "text_direction": "Support for LTR and RTL languages",
            "number_formatting": "Locale-specific number formatting",
            "date_formatting": "Various date format styles",
            "currency_formatting": "Currency symbols and formatting",
            "plural_rules": "Language-specific pluralization"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
