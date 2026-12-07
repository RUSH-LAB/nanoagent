"""Runs the student's lookup (src/plugin/resolve.py, through its real NCBI client) on candidate references and prints
what PubMed says, to choose the cases. Run from the repo root with .venv/bin/python."""

import sys

sys.path[:0] = ["submissions/citations-not-on-pubmed/src", "submissions/citations-not-on-pubmed"]
from contract import Reference, ReferenceKind  # noqa: E402
from plugin.client import HttpxClient  # noqa: E402
from plugin.resolve import lookup, reference_key  # noqa: E402

CANDIDATES = [
    ("doi", "10.1038/171737a0"), ("doi", "10.1038/171737b0"), ("doi", "10.1038/35057062"),
    ("doi", "10.1126/science.1058040"), ("doi", "10.1126/science.1225829"), ("doi", "10.1016/j.cell.2006.07.024"),
    ("doi", "10.1073/pnas.74.12.5463"), ("doi", "10.1016/S0022-2836(05)80360-2"), ("doi", "10.1038/227680a0"),
    ("doi", "10.1016/0003-2697(76)90527-3"), ("doi", "10.1056/NEJMoa2034577"), ("doi", "10.1038/s41586-020-2012-7"),
    ("doi", "10.1006/meth.2001.1262"), ("doi", "10.1080/01621459.1958.10501452"), ("doi", "10.1111/j.2517-6161.1972.tb00899.x"),
    ("doi", "10.1056/NEJMoa2034578"), ("doi", "10.1038/nature14539"), ("doi", "10.1093/bioinformatics/btp324"),
    ("doi", "10.1093/nar/gkab1112"), ("doi", "10.1371/journal.pmed.1000097"), ("doi", "10.1136/bmj.n71"),
    ("citation", "Nature|1953|171|737|Watson"), ("citation", "J Biol Chem|1951|193|265|Lowry"),
    ("citation", "Science|1988|239|487|Saiki"), ("citation", "Anal Biochem|1976|72|248|Bradford"),
    ("citation", "J Am Stat Assoc|1958|53|457|Kaplan"), ("citation", "J R Stat Soc Series B Stat Methodol|1972|34|187|Cox"),
    ("citation", "Biometrics|1977|33|159|Landis"), ("citation", "Psychol Bull|1979|86|420|Shrout"),
    ("citation", "Lancet|1986|1|307|Bland"), ("citation", "N Engl J Med|2020|383|2603|Polack"),
    ("citation", "Nature|2015|521|436|LeCun"), ("citation", "Cell|2006|126|663|Takahashi"),
    ("citation", "Nature|1970|227|680|Laemmli"), ("citation", "Methods|2001|25|402|Livak"),
    ("citation", "Proc Natl Acad Sci U S A|1977|74|5463|Sanger"), ("citation", "J Mol Biol|1990|215|403|Altschul"),
    ("citation", "Science|2012|337|816|Jinek"), ("citation", "Nucleic Acids Res|1997|25|3389|Altschul"),
    ("citation", "J Clin Epidemiol|2009|62|1006|Moher"), ("citation", "Stat Med|2002|21|1539|Higgins"),
    ("citation", "BMJ|2003|327|557|Higgins"), ("citation", "Control Clin Trials|1986|7|177|DerSimonian"),
    ("citation", "Journal of Applied Survey Methods|2019|12|44|Okafor"), ("citation", "Biometrika|1965|52|591|Shapiro"),
    ("citation", "Ann Math Stat|1947|18|50|Mann"), ("citation", "J Stat Softw|2015|67|1|Bates"),
]

references = [Reference(ReferenceKind(kind), value) for kind, value in CANDIDATES]
found = lookup(references, HttpxClient(pause=0.5))
for reference in references:
    print(reference.kind.value, reference.value, found[reference_key(reference)])
