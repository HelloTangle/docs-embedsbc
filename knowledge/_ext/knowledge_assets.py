"""Validate knowledge image URLs and export homepage cards."""

import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

from docutils import nodes
from sphinx.errors import SphinxError

from process_md_images import SERVER_BASE_URL

SECTION_LABELS = {
    "processors": ("Processors", "processors/index.html"),
    "guides": ("Engineering Guides", "guides/index.html"),
    "compare": ("Platform Comparisons", "compare/index.html"),
}

VENDOR_LABELS = {
    "allwinner": "Allwinner",
    "amd": "AMD",
    "amlogic": "Amlogic",
    "broadcom": "Broadcom",
    "intel": "Intel",
    "mediatek": "MediaTek",
    "nvidia": "NVIDIA",
    "nxp": "NXP",
    "qualcomm": "Qualcomm",
    "rockchip": "Rockchip",
    "samsung": "Samsung",
    "spacemit": "SpacemiT",
    "ti": "TI",
}

CALCULATOR_PAGES = {
    "guides/edge-ai/estimate-ram-edge-ai": "Edge AI RAM Budget Calculator",
    "guides/storage/emmc-health-on-linux": "eMMC & NVMe Write Endurance Calculator",
    "guides/linux/measure-embedded-device-power": "Embedded Power, Battery & Thermal Budget Calculator",
    "guides/linux/can-fd-socketcan": "CAN & CAN FD Bus Load Calculator",
    "guides/linux/embedded-linux-offline-telemetry-queue": "Offline Telemetry & 5G Outage Buffer Calculator",
    "guides/linux/pcie-bandwidth-embedded-ai": "PCIe Bandwidth Calculator",
    "compare/modbus-rtu-vs-tcp": "Modbus RTU Scan Time Calculator",
    "guides/linux/calculate-display-bandwidth": "Display Bandwidth Calculator",
    "guides/linux/mipi-csi-2-basics": "MIPI CSI-2 Lane Bandwidth Calculator",
    "guides/linux/size-embedded-vision-buffers": "Embedded Vision Frame Buffer Calculator",
    "guides/linux/ddr-bandwidth-embedded-vision": "Embedded Vision DDR Bandwidth Calculator",
}


def validate_images(app, doctree):
    for image in doctree.findall(nodes.image):
        uri = image["uri"]
        if not uri.startswith(SERVER_BASE_URL + "/"):
            docname = app.env.current_document.docname
            raise SphinxError(
                f"{docname}: upload the image to R2 and use its {SERVER_BASE_URL}/ URL: {uri}"
            )


SPEC_CHIP_PATTERNS = (
    re.compile(r"\b\d+(?:\.\d+)?\s*(?:dense\s+)?TOPS\b", re.I),
    re.compile(r"\bCortex-[AMR]\d+[A-Z]*\b"),
    re.compile(r"\bZen\s*\d+\b|\bRISC-V\b|\bx86-64\b|\bAlder Lake-N\b", re.I),
    re.compile(r"\bLPDDR[45]X?(?:-\d+)?\b|\bDDR[2345]\b"),
    re.compile(r"\binline ECC\b|\bECC\b"),
    re.compile(r"\bPCIe\s*(?:Gen\s*)?[234](?:\.\d)?(?:\s*[×x]\d)?\b", re.I),
    re.compile(r"\bUFS\s*\d(?:\.\d)?\b|\bNVMe\b"),
    re.compile(r"\b(?:Dual|Two|Four|\d+×)\s*(?:ISPs?|CSI-2|GbE|CAN FD)\b|\bCAN FD\b|\bTSN\b|\b10 GbE\b", re.I),
    re.compile(r"\b(?:8K|4K60|4K30)\b|\bMIPI\s*(?:CSI-2|DSI)\b|\bEthos-U\d+\b|\bRP1\b|\bQuick Sync\b", re.I),
)


MONTH_ABBR = ("", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _extract_soc_specs(title, summary):
    haystack = f"{title} {summary}"
    chips = []
    seen = set()
    for pattern in SPEC_CHIP_PATTERNS:
        for match in pattern.finditer(haystack):
            token = re.sub(r"\s+", " ", match.group(0)).strip()
            key = token.lower()
            if key in seen:
                continue
            seen.add(key)
            chips.append(token)
            if len(chips) >= 3:
                return chips
    return chips


def export_soc_cards(app, exception):
    if exception is not None or app.builder.format != "html":
        return

    env = app.env
    profiles = []
    for docname, metadata in env.metadata.items():
        if not docname.startswith("processors/") or "soc_updated" not in metadata:
            continue
        try:
            updated = date.fromisoformat(metadata["soc_updated"])
        except ValueError as exc:
            raise SphinxError(f"{docname}: soc_updated must use YYYY-MM-DD") from exc
        profiles.append((updated, docname, metadata.get("soc_summary", "")))

    profiles.sort(key=lambda profile: (-profile[0].toordinal(), profile[1]))
    cards = []
    for updated, docname, summary in profiles:
        parts = docname.split("/")
        vendor_slug = parts[1] if len(parts) > 2 else ""
        vendor = VENDOR_LABELS.get(vendor_slug, vendor_slug.upper() if vendor_slug else "")
        title = env.titles[docname].astext()
        cards.append({
            "title": title,
            "url": app.builder.get_target_uri(docname),
            "summary": summary,
            "date": updated.isoformat(),
            "date_label": f"{MONTH_ABBR[updated.month]} {updated.year}",
            "vendor": vendor,
            "vendor_slug": vendor_slug,
            "specs": _extract_soc_specs(title, summary),
        })
    manifest = Path(app.outdir) / "_soc_cards.json"
    manifest.write_text(json.dumps(cards, ensure_ascii=False), encoding="utf-8")


def add_article_lastmod(app, exception):
    if exception is not None or app.builder.format != "html":
        return

    updated_urls = {}
    for docname, metadata in app.env.metadata.items():
        if "content_updated" not in metadata:
            continue
        value = metadata["content_updated"]
        try:
            updated = date.fromisoformat(value)
        except (TypeError, ValueError) as exc:
            raise SphinxError(f"{docname}: content_updated must use YYYY-MM-DD") from exc
        if value != updated.isoformat():
            raise SphinxError(f"{docname}: content_updated must use YYYY-MM-DD")
        url = urljoin(app.config.html_baseurl, app.builder.get_target_uri(docname))
        updated_urls[url] = value

    if not updated_urls:
        return
    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", namespace)
    sitemap_path = Path(app.outdir) / app.config.sitemap_filename
    sitemap = ET.parse(sitemap_path)
    for entry in sitemap.getroot():
        url = entry.findtext(f"{{{namespace}}}loc")
        if url in updated_urls:
            lastmod = entry.find(f"{{{namespace}}}lastmod")
            if lastmod is None:
                lastmod = ET.SubElement(entry, f"{{{namespace}}}lastmod")
            lastmod.text = updated_urls[url]
    sitemap.write(sitemap_path, encoding="utf-8", xml_declaration=True)


def _plain_text(value):
    return html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


def _extract_meta_description(doctree):
    if doctree is None:
        return ""
    for meta in doctree.findall(nodes.meta):
        if meta.get("name") == "description" and meta.get("content"):
            return str(meta["content"]).strip()
    return ""


def _extract_primary_image(doctree):
    if doctree is None:
        return ""
    for image in doctree.findall(nodes.image):
        uri = image.get("uri")
        if uri:
            return str(uri).strip()
    return ""


def inject_structured_data(app, pagename, templatename, context, doctree):
    if doctree is None or app.builder.format != "html":
        return
    if pagename in {"search", "genindex"}:
        return

    base_url = app.config.html_baseurl.rstrip("/") + "/"
    page_url = urljoin(base_url, app.builder.get_target_uri(pagename))
    headline = _plain_text(context.get("title", ""))
    description = _extract_meta_description(doctree)
    primary_image = _extract_primary_image(doctree)
    metadata = app.env.metadata.get(pagename, {})
    modified = metadata.get("content_updated") or metadata.get("soc_updated")

    is_collection = pagename == "index" or pagename.endswith("/index")
    org_id = base_url + "#organization"
    org = {
        "@type": "Organization",
        "@id": org_id,
        "name": "EmbedSBC Docs",
        "url": base_url,
    }
    article = {
        "@type": "CollectionPage" if is_collection else "TechArticle",
        "@id": page_url + ("#webpage" if is_collection else "#article"),
        "url": page_url,
        "name": headline,
        "inLanguage": "en",
        "publisher": {"@id": org_id},
    }
    if not is_collection:
        article["headline"] = headline
        article["author"] = {"@id": org_id}
        article["mainEntityOfPage"] = {"@type": "WebPage", "@id": page_url}
    if description:
        article["description"] = description
    if primary_image:
        article["image"] = primary_image
    if modified:
        article["dateModified"] = str(modified)

    crumbs = [
        {
            "@type": "ListItem",
            "position": 1,
            "name": "EmbedSBC Docs",
            "item": base_url,
        }
    ]
    top_section = pagename.split("/", 1)[0]
    if top_section in SECTION_LABELS:
        sec_name, sec_rel = SECTION_LABELS[top_section]
        sec_url = urljoin(base_url, sec_rel)
        crumbs.append({
            "@type": "ListItem",
            "position": 2,
            "name": sec_name,
            "item": sec_url,
        })
        if pagename != f"{top_section}/index":
            crumbs.append({
                "@type": "ListItem",
                "position": 3,
                "name": headline,
                "item": page_url,
            })

    graph = [org, article]
    if len(crumbs) >= 2:
        breadcrumb_id = page_url + "#breadcrumb"
        article["breadcrumb"] = {"@id": breadcrumb_id}
        graph.append({
            "@type": "BreadcrumbList",
            "@id": breadcrumb_id,
            "itemListElement": crumbs,
        })

    if pagename in CALCULATOR_PAGES:
        calc_node = {
            "@type": "WebApplication",
            "@id": page_url + "#calculator",
            "name": CALCULATOR_PAGES[pagename],
            "url": page_url,
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Any",
            "isAccessibleForFree": True,
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "USD",
            },
            "publisher": {"@id": org_id},
        }
        if description:
            calc_node["description"] = description
        graph.append(calc_node)

    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    safe_payload = payload.replace("</", "<\\/").replace("<!--", "<\\!--")
    script_tag = f'\n<script type="application/ld+json">{safe_payload}</script>'
    context["metatags"] = context.get("metatags", "") + script_tag


def setup(app):
    app.connect("doctree-read", validate_images, priority=400)
    app.connect("html-page-context", inject_structured_data, priority=500)
    app.connect("build-finished", export_soc_cards, priority=800)
    app.connect("build-finished", add_article_lastmod, priority=900)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
