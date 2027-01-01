"""Read-only source bundles imported at 7a0c619d97b9a83ca198c9f697d866c832eef124.

Reports were excluded from that export. Only these exact ledger-bound bundles
can be replayed without a report directory. Never infer this list at runtime
or add new refreshes to it. Each value hashes the concatenated binary SHA-256
digests of complete.json, source.json, market.csv and analysis.json, in order.
"""

from typing import Final

ARCHIVED_SOURCES: Final = {
    "mvp-eod-20261126T153559Z": "52dcb9aedef7d74059412f4f3c4333228778233cb4bff5ea20b0737f92d6b40b",
    "mvp-eod-20261129T011247Z": "970ff0fa068030d124b80c1b77bd82f4dc7b5236d94a6c1d38706bc46659da84",
    "mvp-eod-20261129T025600Z": "6781806225636e1f280611bbfc1496673dcf050a465308dddee1c85af320217c",
    "mvp-eod-20261202T125255Z": "a8ba5137f1ecd6d200988ddf98c0f8aee91cc84004b72bfdd333d8b1ddaca20e",
    "mvp-eod-20261202T150227Z": "0c23de20a484d5aceef2084ec222c89e3c2aa31166e14b6c87b387f582fd67c7",
    "mvp-eod-20261203T023704Z": "0e15a84fd12c5836dd8cdabac25b33694d8047dee63cd01c316f00cec08ac678",
    "mvp-eod-20261206T021625Z": "6d518c8de07c077a025154cb25c94495358506ac095949f8d6a45b3f4a0cfc0f",
    "mvp-eod-20261214T020202Z": "150e0e2edba855a18cf9ab636c1998c0a183173d7c162d1dd34ff75b0382a5da",
    "mvp-eod-20261222T001505Z": "403277562587509fb89b40a7ed75fccf4671aef628571d2c9f2ed93b90a52bde",
    "mvp-eod-20261222T223144Z": "c16afd2498ca5b2b6dbd837a905d4156b556ddfedfed39ab676a9729bd2c9568",
    "mvp-eod-20261224T223123Z": "43c44f10ba25676555747b8ae3c0112c81fe16bd235d6164c40ec007263fdc7d",
    "mvp-eod-20261228T223227Z": "b8b9252093afe9208308d31c5b452cb2b07f19cac0547ef57b869d1ff0bc96ea",
    "mvp-eod-20261229T223125Z": "8b579494a27a6ace943ade30b95b1dba6ec513830380aff9d38f97c2960ef1ef",
    "mvp-eod-20261231T223158Z": "1cecdcd018d9ba3e930e42c5cb34a671fcdbbb7f6d4bea8689c59386edcb2334",
}
