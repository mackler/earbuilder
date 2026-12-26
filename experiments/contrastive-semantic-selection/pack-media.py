from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
credit=('UD Slovak-SNK r2.15, Katarína Gajdošová, Mária Šimková and Daniel Zeman. '
        'Adapted questions, contrasts, illustrations and review tracks. CC BY-SA 4.0. '
        'https://github.com/UniversalDependencies/UD_Slovak-SNK/tree/r2.15 '
        'https://creativecommons.org/licenses/by-sa/4.0/ . Slovak synthesis: Piper sk_SK-lili-medium.')
with ZipFile('listening-review.zip','w',ZIP_DEFLATED) as z:
    for p in sorted(Path('listening').iterdir()):z.write(p,p.name)
    z.writestr('CREDITS.txt',credit)
    z.write('rights.md','SOURCE-NOTICE.md')
