"""Generate the Frappe 16 desk files (desktop tile, Dock, Sidebars) of this app.
Edit SPEC, run from the repo root, then `bench --site <site> migrate`."""
import datetime, json, os, re

SPEC = {'app': 'posawesome',
 'app_title': 'POS Awesome',
 'logo': '/assets/posawesome/icons/desktop_icons/solid/pos_awesome.svg',
 'tiles': [{'label': 'POS Awesome', 'link': 'auto'}],
 'rail': [{'title': 'POS Awesome',
           'module': 'POSAwesome',
           'icon': 'store',
           'items': [('page', 'Point of Sale', 'posapp', 'monitor'),
                     ('workspace', 'Home', 'POS Awesome', 'house'),
                     ('doctype', 'Opening Shift', 'POS Opening Shift', 'door-open'),
                     ('doctype', 'Closing Shift', 'POS Closing Shift', 'door-closed')]},
          {'title': 'POS Offers',
           'module': 'POSAwesome',
           'icon': 'badge-percent',
           'items': [('doctype', 'POS Offer', 'POS Offer', 'badge-percent'),
                     ('doctype', 'POS Coupon', 'POS Coupon', 'ticket-percent'),
                     ('doctype', 'Referral Code', 'Referral Code', 'user-plus'),
                     ('doctype', 'Delivery Charges', 'Delivery Charges', 'truck')]},
          {'title': 'POS Stock',
           'module': 'POSAwesome',
           'icon': 'warehouse',
           'items': [('report', 'Rack Stock Balance', 'Rack Stock Balance', 'chart-column'),
                     ('doctype', 'Rack List', 'Rack List', 'list'),
                     ('doctype', 'Logical Rack', 'Logical Rack', 'layers')]},
          {'title': 'POS Setup',
           'module': 'POSAwesome',
           'icon': 'settings',
           'items': [('doctype', 'POS Profile', 'POS Profile', 'store'),
                     ('section',
                      'Mpesa',
                      'smartphone',
                      [('doctype', 'Payment Register', 'Mpesa Payment Register'),
                       ('doctype', 'C2B Register URL', 'Mpesa C2B Register URL')])]}]}

NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
ROOT = SPEC["app"]
scrub = lambda s: s.replace(" ", "_").replace("-", "_").lower()
slug = lambda s: re.sub(r"\s+", "-", s.lower().replace("&", " and ").strip())
FLAGS = {"added": 0, "child": 0, "collapsible": 1, "hidden": 0, "indent": 0,
         "is_default_module": 0, "keep_closed": 0, "open_in_new_tab": 0, "show_arrow": 0}
TYPES = {"doctype": "DocType", "report": "Report", "workspace": "Workspace",
         "page": "Page", "dashboard": "Dashboard"}


def meta(doctype, name):
    return {"app": SPEC["app"], "creation": NOW, "modified": NOW, "docstatus": 0, "idx": 0,
            "doctype": doctype, "name": name, "owner": "Administrator",
            "modified_by": "Administrator", "standard": 1}


def dump(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print("wrote", path)


def link(kind, label, target, icon=None, child=0):
    row = {**FLAGS, "type": "Link", "label": label, "child": child}
    if kind == "url":
        row.update(link_type="URL", url=target)
    else:
        row.update(link_type=TYPES[kind], link_to=target)
    if icon:
        row["icon"] = icon
    return row


def rows(items):
    out = []
    for it in items:
        if it[0] == "section":
            _, label, icon, children = it
            out.append({**FLAGS, "type": "Section Break", "label": label, "icon": icon,
                        "link_type": "DocType", "indent": 1, "keep_closed": 1})
            out += [link(*c, child=1) for c in children]
        else:
            out.append(link(*it))
    return [{"doctype": "Sidebar Item", "parentfield": "items", "parenttype": "Sidebar",
             "idx": i, **r} for i, r in enumerate(out, 1)]


bad = [r["title"] for r in SPEC["rail"] if re.search(r"[/?#%\\]", r["title"])]
assert not bad, f"unroutable characters in titles: {bad}"
assert len({slug(r["title"]) for r in SPEC["rail"]}) == len(SPEC["rail"]), "duplicate slugs"

for r in SPEC["rail"]:
    doc = meta("Sidebar", r["title"])
    doc.update(title=r["title"], module=r["module"], header_icon=r["icon"], items=rows(r["items"]))
    s = scrub(r["title"])
    dump(f"{ROOT}/{scrub(r['module'])}/sidebar/{s}/{s}.json", doc)

dock = meta("Dock", SPEC["app"])
dock.update(user="", items=[{"added": 0, "hidden": 0, "icon": r["icon"], "link_type": "Sidebar",
                             "link_to": r["title"], "title": r["title"]} for r in SPEC["rail"]])
dump(f"{ROOT}/dock/{SPEC['app']}/{SPEC['app']}.json", dock)

# A bare /desk/<sidebar> only opens when a workspace has the same slug, so the tile names the first page too.
first, (kind, _label, target) = slug(SPEC["rail"][0]["title"]), SPEC["rail"][0]["items"][0][:3]
page = {"report": "query-report/" + target, "page": target}.get(kind, slug(target))
first_url = f"/desk/{first}" if kind == "workspace" and page == first else f"/desk/{first}/{page}"
for n, t in enumerate(SPEC["tiles"]):
    tile = meta("Desktop Icon", t["label"])
    tile.update(label=t["label"], icon_type="App", link_type="External", hidden=0, idx=20 + n,
                link=first_url if t["link"] == "auto" else t["link"],
                logo_url=t.get("logo", SPEC["logo"]), roles=[])
    dump(f"{ROOT}/desktop_icon/{scrub(t['label'])}.json", tile)

print(f"\nhooks.add_to_apps_screen route: {first_url}")
