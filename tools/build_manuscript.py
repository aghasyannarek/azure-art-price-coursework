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
    heading = '''# ԿՈՒՐՍԱՅԻՆ ԱՇԽԱՏԱՆՔ

## Արվեստի գործերի գների կանխատեսման մոդելների բաշխված ուսուցման և օպտիմալացման համակարգի մշակում Azure Cloud-ում

Ուսանող՝ **Նարեկ Աղասյան**  
Փորձերի ամսաթիվ՝ **13 նոյեմբերի 2026 թ. (UTC)**

[Ծրագրային պահոց](https://github.com/aghasyannarek/azure-art-price-coursework) · [Սկզբնական առաջադրանք](docs/source/coursework-brief.md) · [Չափումների ամփոփում](reports/experiment-results.md)

Բովանդակություն՝ ներածություն, բաշխված ուսուցման հիմքերը, համակարգի նախագծում, փորձերի համեմատություն, եզրակացություններ, աղբյուրներ և գործարկման հավելված։

'''
    sources = sorted((ROOT / 'docs/chapters').glob('*.md')) + [ROOT / 'docs/references.md']
    text = heading + '\n\n---\n\n'.join(relative_links(p.read_text(), p) for p in sources)
    text += '''

---

# Հավելված․ գործարկում և հանձնվող ֆայլեր

Սկսել [տեղադրման ուղեցույցից](docs/01-start.md), ապա հետևել [տվյալների](docs/02-data.md), [Azure setup-ի](docs/03-azure.md), [փորձերի](docs/04-experiments.md) և [GitHub-ի](docs/05-github.md) հրահանգներին։ Պաշտպանության հարցերն ու բացատրությունները՝ [ուղեցույցում](docs/06-defense.md)։

Ավարտված փորձերի թվային հիմքը՝ [scaling summary](reports/scaling-summary.json), [CSV](reports/scaling-runs.csv), [sweep trials](reports/sweep-results.json), [վերջնական գնահատում](reports/final-evaluation.json)։ [Ընտրված մոդելը](models/best/selection.json) ունի checkpoint-ի և տվյալների SHA256-ը։ Իրական workbook-ը, պատրաստված dataset-ը և միջանկյալ մեծ ֆայլերը չեն ներառվում Git-ում․ դրանք վերականգնվում են attribution-ով պահպանված download/prepare գործիքներով։

```bash
python -m src.predict --model-dir models/best --input examples/artworks.csv --output predictions.csv
```

`examples/artworks.csv`-ը պատկերավոր արհեստական input է․ ստացվող գինը շուկայական գնահատման երաշխիք չէ։

```bash
python -m tools.build_results
python -m tools.build_manuscript
```

Առաջին հրամանը պահանջում է տեղային ներբեռնված վեց scaling artifact-ները։ Երկրորդը միավորում է հանձնվող Markdown գլուխները։ Azure Studio-ում job ID-ներով հասանելի են լրիվ logs-ը և MLflow պատմությունը։
'''
    (ROOT / 'COURSEWORK.md').write_text(text, encoding='utf-8')


if __name__ == '__main__':
    build()
