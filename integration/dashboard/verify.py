"""Chrome regression checks for the local candidate. Reports counts only."""
from playwright.sync_api import sync_playwright

import swfl_validacion_final_paso8 as audit
from integration.indicator_contract import FIELDS
from integration.dashboard.server import HOST


CHART = """() => {
    const svg = document.querySelector('#trend-svg');
    const bounds = svg.getBoundingClientRect();
    const labels = [...svg.querySelectorAll('text')];
    const boxes = labels.map(el=>el.getBoundingClientRect());
    const ticks = labels.slice(0,4).map(el=>el.textContent);
    const key = document.querySelector('#trend-variable').value;
    const paths = [...svg.querySelectorAll('path')];
    const valid = paths.length===2 && paths.every((path,i)=>{
        const side = i?'scenario':'baseline';
        const coords = path.getAttribute('d').slice(1).split('L');
        return coords.length===rows.length && coords.every((pair,j)=>{
            const [x,y]=pair.split(',').map(Number);
            return x>=0 && x<=900 && y>=0 && y<=230;
        }) && labels.some(l=>l.textContent===format(fields.find(f=>f.key===key),rows.at(-1)[side][key]));
    });
    return valid && new Set(ticks).size===4 && boxes.every((r,i)=>
        r.width>0 && r.left>=bounds.left-1 && r.right<=bounds.right+1 &&
        r.top>=bounds.top-1 && r.bottom<=bounds.bottom+1 &&
        boxes.slice(i+1).every(t=>r.right<=t.left || t.right<=r.left || r.bottom<=t.top || t.bottom<=r.top));
}"""

INTERPRET = """() => {
    const {baseline:b,scenario:s}=rows.at(-1);
    const tiles=[...document.querySelectorAll('#signal-grid .signal-tile')];
    return tiles.length===14 && fields.every((f,i)=>{
        const a=b[f.key],z=s[f.key],tile=tiles[i];
        const change=Number(z.toFixed(f.decimals))-Number(a.toFixed(f.decimals));
        return tile.querySelector('small').textContent==='Base: '+format(f,a) &&
            tile.querySelector('strong').textContent==='Estimado: '+format(f,z) &&
            tile.classList.contains(change>0?'up':change<0?'down':'flat');
    }) && document.querySelector('#date-note').textContent.includes(period(rows[0])) &&
        [...document.querySelectorAll('.kpi-name')].every(el=>el.textContent.includes(shortMonth(monthDate(rows.at(-1)))));
}"""


def main():
    history = audit.read_data()
    choice, _ = audit.calibration(history)
    future = {c: audit.extend_six_months(v, choice, "2026-10") for c, v in history.items()}
    engine = audit.ConservativeScenarioEngine(future, train_end="2026-10")
    count = cases = charts = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", args=["--disable-background-networking"])
        page = browser.new_page(viewport={"width": 1550, "height": 950})
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(exc))
        page.goto("http://" + HOST)

        def wait():
            page.wait_for_selector("body[data-ready=ok]")

        wait()
        cities = page.locator("#city option").all_text_contents()
        assert len(set(cities)) == 9
        for city in cities:
            page.select_option("#city", label=city)
            wait()
            for h in (4, 5, 6):
                page.select_option("#horizon", str(h))
                wait()
                controls = FIELDS[:7]
                for idx in range(9):
                    edits = {}
                    selected = () if idx == 0 else controls[idx-1:idx] if idx < 8 else controls
                    for f in selected:
                        value = int(float(page.input_value("#" + f.key)) * 1.1) + 1
                        edits[f.index] = ("value", value)
                        if idx == 8:
                            page.eval_on_selector("#slide-" + f.key,
                                "(s,v)=>{s.value=v;s.dispatchEvent(new Event('input'))}", value)
                        else:
                            page.fill("#" + f.key, str(value))
                    wait()
                    expected = engine.simulate(city, audit.FIRST, edits, ahead=h)
                    observed = page.evaluate("rows")
                    assert len(observed) == len(expected) == h
                    for row, ref in zip(observed, expected):
                        assert row["month"] == ref["mes"] and row["city"] == ref["ciudad"]
                        for key, side in (("baseline", "base"), ("scenario", "escenario")):
                            for f in FIELDS:
                                assert row[key][f.key] == ref[side][audit.DISPLAY[f.index]], (city, h, idx, f.key)
                                count += 1
                    assert page.evaluate(INTERPRET), (city, h, idx)
                    cases += 1
                    if city == "Cape Coral" and idx in (0, 8):
                        for width, height in ((1366, 768), (1920, 1200)):
                            page.set_viewport_size({"width": width, "height": height})
                            for field in FIELDS:
                                page.select_option("#trend-variable", field.key)
                                assert page.evaluate(CHART), (h, idx, width, field.key)
                                charts += 1
                    if idx:
                        page.click("#reset")
                        wait()
            print("Cases", cases, "values", count, "charts", charts, flush=True)
        for tab in ("interpret", "indicators", "relations", "general"):
            page.click(f"[data-tab={tab}]")
            assert page.locator(f"[data-tab={tab}].active").count() == 1
        assert not errors
        browser.close()


if __name__ == "__main__":
    main()
