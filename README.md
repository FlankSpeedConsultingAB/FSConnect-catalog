# FSConnect catalog

The list of Flank Speed Business Central apps that **FlankSpeed Connect** shows on its Connect Hub.
Every installation reads [`catalog.json`](catalog.json) from this repository, so a change here reaches all of
them without a new build of the app.

Where an installation looks, in order:

1. `https://raw.githubusercontent.com/FlankSpeedConsultingAB/FSConnect-catalog/main/catalog.json` (this file)
2. `https://flankspeed.se/fsconnect/catalog.json` (a copy on the web site; keep it in step with this file)
3. the list built into the app

Installations read the catalog at most once per update interval (default 24 hours), when the Connect Hub or the
product list opens, or right away with **Update Catalog Now**. The URLs and interval are on **Flank Speed Connect
Setup** in Business Central.

## Format (schemaVersion 1)

```json
{
  "schemaVersion": 1,
  "version": "2026-12-15",
  "products": [
    {
      "appId": "4a6eacd3-6a3e-4a7e-9583-f957da9b8834",
      "name": "Settled",
      "description": "One line, at most 250 characters.",
      "category": "Settlement",
      "sortOrder": 10,
      "icon": "S",
      "latestVersion": "1.5.0.321",
      "parentAppId": "",
      "webUrl": "https://flankspeed.se/produkter/settled/",
      "marketplaceUrl": "",
      "hidden": false
    }
  ]
}
```

- `appId`: the `id` from the app's `app.json`. Installed detection uses it.
- `category`: `Settlement`, `Documents`, `Integrations`, `Billing` or `Tools`. Unknown values are shown under Tools.
- `sortOrder`: position within the category. `icon`: one or two letters.
- `latestVersion`: the newest released version (major.minor.build.revision). Installations where an older version is
  installed show "Update available". Update it when you release; leave it empty if unknown. It is always taken from
  this file, also for rows marked Keep Local Changes.
- `parentAppId`: empty for a main product. Set it to a main product's `appId` to list the app as an add-on inside that
  product's card (Settled Reports, AAC, BI, E-Documents and Portal are add-ons of Settled). One level only: the parent
  must be a main product in this file.
- `webUrl` / `marketplaceUrl`: http(s) links, or empty to hide the Read more / Get it button.
- `hidden: true` takes a product off the hub but keeps it in the product list.
- **The file is the catalog:** a product you remove from the file is deleted from installations on their next update
  (unless someone marked it Keep Local Changes there). An empty `products` list is rejected, so a broken edit can't
  wipe the catalog. Installations on FlankSpeed Connect builds before add-on support ignore `parentAppId` and keep
  removed products.
- Change `version` (a date) whenever you edit the file; it shows on the setup page.

Rows that someone changed by hand in Business Central (marked **Keep Local Changes**) are not overwritten.

## Checking a change

`python scripts/validate.py` checks the file against the same rules the app applies, and runs on every push.
If the file is invalid, every installation rejects it and falls back to flankspeed.se and then the built-in list,
so check before you push to `main`.
