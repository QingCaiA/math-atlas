"""Register the shipped example once. Never replace another record."""
from contextlib import closing
from base import ROOT, BASE
from catalog import TARGET, build, research
from register import register
from display import render


def main():
    if not TARGET.exists():
        build()
    with closing(research()) as db:
        exists = db.execute("select 1 from studies where id='A-DEMO'").fetchone()
    if exists:
        print("A-DEMO 已在本地库中，保留原记录。")
        render()
    else:
        register(ROOT / "examples" / "card.json")
        print("示例 A-DEMO 已登记。")
    print("查看摘要  python -X utf8 atlas.py prep A-DEMO --compact")
    print("本地目录 ", BASE / "index.html")


if __name__ == "__main__":
    main()
