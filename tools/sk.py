"""스킬 자산(폰트·엠블럼·캐릭터·배경) 폴더 위치를 찾는다.

예전 위치: /root/.claude/skills/synced/<id>/<스킬>/assets
새 위치:   /root/.claude/plugins/synced/<id>/<스킬>/skills/<스킬>/assets
어느 쪽이든 f"{SK}/<스킬>/assets/..." 로 쓸 수 있게, 새 위치면 링크 폴더를 만들어 돌려준다.
"""
import glob
import os

ID = "cb94fcbf-0c60-4c80-8390-fd8ace2f3e41_81959943-3978-4796-8e6d-d6065c67dbbf"


def find_sk():
    old = f"/root/.claude/skills/synced/{ID}"
    if os.path.isdir(f"{old}/card-news-fonts/assets"):
        return old
    link = os.path.expanduser("~/.cache/cardnews-sk")
    os.makedirs(link, exist_ok=True)
    for d in glob.glob("/root/.claude/plugins/synced/*/*/skills/*/assets"):
        skill_dir = os.path.dirname(d)
        name = os.path.basename(skill_dir)
        dst = os.path.join(link, name)
        if not os.path.exists(dst):
            os.symlink(skill_dir, dst)
    return link


SK = find_sk()
