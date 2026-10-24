import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0 Safari/537.36")


def download_image(url, cfg):
    limit = cfg["app"]["download_max_mb"] * 1024 * 1024
    if not url.startswith(("http://", "https://")):
        raise ValueError("الرابط يجب أن يبدأ بـ http أو https")
    headers = {"User-Agent": UA, "Referer": "/".join(url.split("/")[:3])}
    try:
        res = requests.get(url, headers=headers, stream=True,
                           timeout=cfg["app"]["download_timeout"])
        res.raise_for_status()
        data = res.raw.read(limit + 1, decode_content=True)
    except requests.RequestException as err:
        raise ValueError("تعذّر تحميل الصورة من هذا الرابط") from err
    if len(data) > limit:
        raise ValueError("الصورة أكبر من الحد المسموح")
    return data
