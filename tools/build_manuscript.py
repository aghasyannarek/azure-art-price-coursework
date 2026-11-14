"""Assemble the Armenian Markdown coursework, preserving repository-relative links."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def relative_links(text, source):
    def replace(match):
        prefix, target = match.group(1), match.group(2)
        if re.match(r'^[a-zA-Z][\w+.-]*:', target) or target.startswith('#'):
            return match.group(0)
        path, separator, anchor = target.partition('#')
        resolved = (source.parent / path).resolve().relative_to(ROOT).as_posix()
        return prefix + resolved + (separator + anchor if separator else '') + ')'
    return re.sub(r'(!?\[[^\]]*\]\()([^\s)]+)\)', replace, text)


def build():
    heading = """# ԿՈՒՐՍԱՅԻՆ ԱՇԽԱՏԱՆՔ

## Արվեստի գործերի գների կանխատեսման մոդելների բաշխված ուսուցման և օպտիմալացման համակարգի մշակում Azure Cloud-ում

Ուսանող՝ **Նարեկ Աղասյան**

Փորձերի կատարման օր՝ **13 նոյեմբերի 2026 թ.**

Գրավոր տարբերակի թարմացման օր՝ **14 նոյեմբերի 2026 թ.**

## Բովանդակություն

- Ներածություն
- 1 Բաշխված ուսուցման և օպտիմալացման հիմքերը
- 2 Ուսուցման համակարգի նախագծումը
- 3 Փորձարարական իրականացումը և համեմատությունը
- Եզրակացություններ
- Գրականության ցանկ
- Հավելվածներ

"""
    sources = sorted((ROOT / "docs/chapters").glob("*.md"))
    sources += [ROOT / "docs/references.md", ROOT / "docs/appendices.md"]
    text = heading + "\n\n".join(relative_links(p.read_text(), p) for p in sources)
    (ROOT / "COURSEWORK.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    build()
