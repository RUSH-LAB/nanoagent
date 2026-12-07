"""What arXiv gave for each case, saved once by ~/Code/nanoagent-taskgen/arxiv-source/save_facts.py with the student's
search_papers and download_source: the paper the request describes, the folder its source belongs in, and every file
the source unpacks to with its sha256. The check of a run: the answer names the paper, and the folder holds exactly
those files, byte for byte."""

import hashlib
import json
import re
from pathlib import Path

from arxiv import fetch
from unpack import unpack_source

MAX_DOWNLOAD = 100 * 1024 * 1024

FACTS = {'001': {'arxiv_id': '1512.03385',
         'folder': 'papers/1512.03385',
         'files': {'cvpr.sty': '8c918db87b4867cc2ffbf65442e231498ebe045dc8e70bef1fcf4dd6d2415542',
                   'cvpr_eso.sty': 'd198f4c276516b07fcd6200246c0aec3380dca3bd64f872f4b2adf9c74d59183',
                   'eps/arch.pdf': '075c142614b8eeb713c0a343f0749d38aeccb62967fdc26b97863d0d62ebf635',
                   'eps/block.pdf': '9563cab5709380b48c55be497a0f392d4660f758fcdb5ae7089ffcfbac8c6452',
                   'eps/block_deeper.pdf': 'f57aef80223b36793a4f3f14706518aaca372e00790b7f489690b9c6d8bb6396',
                   'eps/cifar.pdf': '27a05ca64835ddabfe02afa5f66527dfeae3f8e5c50cb0b1732d3ef8d362293c',
                   'eps/imagenet.pdf': '69f25426a6eee18fcc02e4dec0e8b598841d0c9aadd944c7c7253264436f7a98',
                   'eps/std.pdf': '178dbe0429c443a43becdd444d0f3e134e22679bb4a49b9809af664f844cd004',
                   'eps/teaser.pdf': '94999b9ccca5e06224c4b5e8a4bbf6bb125617f4ae0544194639eb18d4b6def8',
                   'eso-pic.sty': 'd56872a5b96c3d3aae9cf88db07896047b52c55358189f22828d90ecdaba9fb4',
                   'ieee.bst': '88a77e2739a8411a161025d3455a6331bffe6a3207e551c470aeb1bac85181d5',
                   'residual_v1_arxiv_release.bbl': 'c7b508b1ce0c440108a3368be7cec03c2db25639cc1143a87643742303d30d1e',
                   'residual_v1_arxiv_release.tex': '5d263d192d0d1ee84ec64c1cfd876769a42dfb80882c7f8f9490814f0c1d13ca'}},
 '002': {'arxiv_id': '1412.6980',
         'folder': 'papers/1412.6980',
         'files': {'0_adam_main.pdf': '11dc76984a872a9221366a4b6bdd6964d14ee8aa72572922d92f30a0ed14a338',
                   'arxiv.tex': '5bd86a62ddb8e3170a97a1347ce885a777815d23b8fbc0963b4e656028cb5eea'}},
 '003': {'arxiv_id': '1502.03167',
         'folder': 'refs/1502.03167',
         'files': {'arx.bbl': 'bbee05471b20b95947f7722da9d4d82ab58ce6b1acb044bab2421a936509924a',
                   'arx.tex': '639ce1c55730164a86855d98910fbe7ec19ad2fb1568dc4d118be475867fdabc',
                   'evo-bn.eps': 'cd0132bd608b02b8ca8e3ee78021c99ced2cd1780b1b794860b5851feae8c52a',
                   'evo.eps': 'fda5cd71cb6f40765c20139caa98d5dcc0fb3e63e027c6603c213e16a46b2347',
                   'inception-compare.eps': '82e222831d42e51202df047ea89d100146d4648ebea8953cb3d9d2a0c1569962',
                   'mnist.eps': '0d48a2de0389cad50f8b30575ce52fc0b21fe1c307b18df3bcc291b1abcb6e1e',
                   'stackengine.sty': '0a925aee6c34eee3f09b1388671fff969a4620e5b3356a45ec774b6ed3570f34'}},
 '004': {'arxiv_id': '1406.2661',
         'folder': 'reading/1406.2661',
         'files': {'1dsubspace.png': '945d9743ad879f72b4fb6504f9246d82f40c2fb29ee5f4f77899ed46d1801f56',
                   '1dsubspace2.png': 'ee0811e4d5377bc7d3cf0c69630399992009ee91742af16d630683ca2764c4df',
                   '2dmanifold.png': 'e294a51b58fb42a696df00a8aef4aa6ee2156f4e91f21eca9d152282a8aeae2b',
                   '2dsubspace.png': 'ec5e50906511e3432934cb0152c664682a7f97f9b596c75eea92f64b3a92b53b',
                   'adversarial.bbl': '5f6a9a611913df8c596f0489b32eeb1e7a3c4ac126f4e7c0eecc7149786ede28',
                   'adversarial.tex': 'd120e7f3347c3b420bc7cc3a4fc053729aae0b7b7e5d1fa1d27d3bfa99434440',
                   'cifar_conv_samples.png': '8a9fbfdfb36c76302fbca2d92b0cc7e90862352b8e57baf867187a9dffcb44a0',
                   'cifar_full_samples.png': '69235f74367384f90a425faae0b792385b96c9b3d6cd5fb0eabf5c3b8114762a',
                   'failure.pdf': '50cafc89c06f60c24b52e43083436c5f2fabb8ecc55791ee895180aacbbac54a',
                   'fig1.pdf': '293f9a1ec6ca9906d0ff465f8fee5b853fa7ce6680775c6a54b3f26f36d13805',
                   'fig2.pdf': 'c31acc976490989744aee15858496108d4cc7381aac470105d85052e03dc4f9d',
                   'fig3.pdf': 'ff6f3641266ced649cf26dc065b8bca631e4a89c42f6f1fdecbdbaf9b9518393',
                   'fig4.pdf': 'dbba6ec677770b0f1c0d55e16d38952923ab0a2714826c7c43a9fba721c84c4e',
                   'helvetica.png': '61ae68a3d9483bbb7f252c6ffd13919ad864b185402ac0157aa07e6f0586fbb4',
                   'mnist2d.png': '4e00f8942ea368ec179b37ed5edc0b1554753d8f0a8fdec8ef3f362e7620e1ab',
                   'mnist2d_small.png': '87e072500b8592c8dbefb60eb24c9b978c202c7ba51023e6f763a0589d63168d',
                   'mnist_samples.png': 'e2cc3411a041c37cc6be0afc938b9617fb99aed30c86f0087da07f6119a6d3b6',
                   'nips14submit_e.sty': '75f96d2d1f3d84b39eced83b47957d2a3b8f70da541aa37832aa7775f199baa0',
                   'stability.pdf': '535c2e5eccbe54a498402e311447a9f95ac5d7f1f6938617396696b727c30048',
                   'tfd_samples.png': 'd1a06cc88c39357487ffdee49ee2a78d7e7661970ad8872bff1143dda617c3ec',
                   'trans.png': 'cef76c55a5aba5452aed8df08c3f3e7ec6aca4768214638d87845cf3cb38872e'}},
 '005': {'arxiv_id': 'hep-th/9711200',
         'folder': 'refs/hep-th_9711200',
         'files': {'main.tex': '71fa181123e2e444786e1044cb85ad983f555f42064b48ae800ab4470a1b5300'}}}


def expected(case):
    return [f"arXiv: {FACTS[case]['arxiv_id']}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_run(run, case, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if lines != expected_lines:
        return {"correct": False, "reason": f"the answer is {lines}, expected {expected_lines}"}
    folder = Path(run) / "workspace" / FACTS[case]["folder"]
    if not folder.is_dir():
        return {"correct": False, "reason": f"there is no folder {FACTS[case]['folder']}"}
    got = {path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
           for path in folder.rglob("*") if path.is_file()}
    want = FACTS[case]["files"]
    if sorted(got) != sorted(want):
        return {"correct": False, "reason": f"{FACTS[case]['folder']} holds {sorted(got)}, expected {sorted(want)}"}
    for name, digest in want.items():
        if got[name] != digest:
            return {"correct": False, "reason": f"{FACTS[case]['folder']}/{name} is not the file arXiv sends"}
    return {"correct": True, "reason": "the paper is right and its source is saved, every file as arXiv sends it"}


def save_source(workspace, case):
    """For ./run.sh check: download and unpack the source with the student's code, as an agent following SKILL.md
    does."""
    folder = Path(workspace) / FACTS[case]["folder"]
    folder.mkdir(parents=True)
    unpack_source(fetch(f"https://export.arxiv.org/src/{FACTS[case]['arxiv_id']}", limit=MAX_DOWNLOAD), folder)
