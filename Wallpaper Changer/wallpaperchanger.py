from PIL import Image, ImageFont, ImageDraw


def add_margin(img, top, left, bottom, right, color):
    """Return a padded copy with the source placed at (left, top).

    For non-negative integer margins and a valid fill color, the output keeps
    the input mode and has size (width + left + right, height + top + bottom).
    Source pixels are preserved and the input image remains unchanged.
    """
    width, height = img.size
    new_width = width + right + left
    new_height = height + top + bottom
    result = Image.new(img.mode, (new_width, new_height), color)
    result.paste(img, (left, top))
    return result


def conv_to_size(path, path_to_save=None):
    z = Image.open(path)
    if z.size[0] / 1920 > z.size[1] / 1080:
        vres = z.size[0] * 1080 / 1920
        vres = vres - z.size[1]
        vres = int(vres / 2)
        res = add_margin(z, vres, 0, vres, 0, (0, 0, 0))
    else:
        hres = z.size[1] * 1920 / 1080
        hres = hres - z.size[0]
        hres = int(hres / 2)
        res = add_margin(z, 0, hres, 0, hres, (0, 0, 0))
    if path_to_save is not None:
        res.save(path_to_save)
    else:
        res.save(path)


def ret_change(ticker):
    import yfinance as yf

    x = yf.Ticker(ticker)
    z = x.history(period="3d")
    return (
        ((z.iloc[-1]["Close"] - z.iloc[-2]["Close"]) / z.iloc[-2]["Close"] * 100).round(2),
        z.iloc[-1]["Close"].round(2),
    )


def main():
    import ctypes
    import os
    import numpy as np
    import requests
    from datetime import datetime

    enable_time = True
    enable_tickers = True
    enable_quote = True
    now = datetime.now()
    current_time = now.strftime("%H:%M:%S")
    tickers = [
        ("^GSPC", "s&p500"),
        ("aapl", "aapl"),
        ("msft", "msft"),
        ("goog", "googl"),
        ("amzn", "amzn"),
        ("tsla", "tsla"),
        ("BTC-USD", "btc"),
        ("ETH-USD", "eth"),
    ]

    z = os.listdir("path/to/folder/containing/images")
    path = "path/to/folder/containing/images" + z[np.random.randint(len(z))]
    z = Image.open(path)

    if z.size[0] / z.size[1] > 1.78 or z.size[0] / z.size[1] < 1.76:
        conv_to_size(path)
        z = Image.open(path)
    z = z.resize((1920, 1080))

    I1 = ImageDraw.Draw(z)
    if enable_quote:
        try:
            myFont = ImageFont.truetype("path/to/.ttf/font/file", 20)
            response = requests.get("http://api.quotable.io/random")
            quote = response.json()
            text = quote["content"] + " - " + quote["author"]
            I1.text((10, 1050), text, font=myFont, fill=(255, 255, 255))
        except Exception:
            pass
    if enable_time:
        try:
            I1.text((1830, 1050), current_time, font=myFont, fill=(255, 255, 255))
        except Exception:
            pass
    if enable_tickers:
        try:
            ticpos = 10
            for ticker, label in tickers:
                change, price = ret_change(ticker)
                I1.text((1670, ticpos), label, font=myFont, fill=(255, 255, 255))
                if change >= 0:
                    I1.text((1750, ticpos), str(change) + "%", font=myFont, fill=(0, 255, 0))
                    I1.text((1830, ticpos), str(price), font=myFont, fill=(0, 255, 0))
                else:
                    I1.text((1750, ticpos), str(abs(change)) + "%", font=myFont, fill=(255, 0, 0))
                    I1.text((1830, ticpos), str(price), font=myFont, fill=(255, 0, 0))
                ticpos += 25
        except Exception:
            pass

    try:
        save_path = "path/to/save/temp/wallpaper/in/.jpg/format"
        z.save(save_path, quality="high")
        ctypes.windll.user32.SystemParametersInfoW(20, 0, save_path, 0)
    except Exception:
        save_path = "path/to/save/temp/wallpaper/in/.png/format"
        z.save("D:/Pictures/temp.png", quality="high")
        ctypes.windll.user32.SystemParametersInfoW(20, 0, save_path, 0)


if __name__ == "__main__":
    main()
