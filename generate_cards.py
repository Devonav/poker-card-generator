from PIL import Image, ImageDraw, ImageFont
import os

# ── Card dimensions ────────────────────────────────────────────────────────────
CARD_W, CARD_H = 500, 700
CORNER_R = 30
BG_COLOR = (255, 255, 255)
BORDER_COLOR = (200, 200, 200)

RED   = (220, 30, 30)
BLACK = (20, 20, 20)

SUITS = {
    "Spades":   {"symbol": "♠", "color": BLACK},
    "Hearts":   {"symbol": "♥", "color": RED},
    "Diamonds": {"symbol": "♦", "color": RED},
    "Clubs":    {"symbol": "♣", "color": BLACK},
}

RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]

# ── Tunable numbers ────────────────────────────────────────────────────────────
CENTER_FONT_SIZE  = 350  # rank letter size in the card center
CENTER_SUIT_SIZE  = 350  # suit symbol size — keep equal to CENTER_FONT_SIZE for 1:1
CENTER_GAP        = 10   # vertical gap between rank and suit in the center

# Optical horizontal nudge (px) per rank to correct visual imbalance
RANK_OPTICAL_OFFSET = {"7": 20}


def load_font(size):
    for path in [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf",
    ]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def text_size(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_center_block(draw, rank, suit_sym, color, font_rank, font_suit):
    rb = draw.textbbox((0, 0), rank,     font=font_rank)
    sb = draw.textbbox((0, 0), suit_sym, font=font_suit)

    rw, rh = rb[2] - rb[0], rb[3] - rb[1]
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]

    # Rank centered in top half, suit centered in bottom half
    rank_cx = (CARD_W - rw) // 2 - rb[0] + RANK_OPTICAL_OFFSET.get(rank, 0)
    rank_cy = (CARD_H // 2 - rh) // 2 - rb[1]

    suit_cx = (CARD_W - sw) // 2 - sb[0]
    suit_cy = CARD_H // 2 + (CARD_H // 2 - sh) // 2 - sb[1]

    draw.text((rank_cx, rank_cy), rank,     font=font_rank, fill=color)
    draw.text((suit_cx, suit_cy), suit_sym, font=font_suit, fill=color)


def make_card(rank, suit_name):
    suit  = SUITS[suit_name]
    sym   = suit["symbol"]
    color = suit["color"]

    img  = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1],
                           radius=CORNER_R, fill=BG_COLOR,
                           outline=BORDER_COLOR, width=3)

    font_center_rank = load_font(CENTER_FONT_SIZE)

    # Measure rank height, then scale suit font until its height matches
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    rb = tmp.textbbox((0, 0), rank, font=font_center_rank)
    target_h = rb[3] - rb[1]

    suit_size = CENTER_SUIT_SIZE
    font_center_suit = load_font(suit_size)
    for _ in range(20):
        sb = tmp.textbbox((0, 0), sym, font=font_center_suit)
        sh = sb[3] - sb[1]
        if abs(sh - target_h) <= 2:
            break
        suit_size = int(suit_size * target_h / sh)
        font_center_suit = load_font(suit_size)

    draw_center_block(draw, rank, sym, color, font_center_rank, font_center_suit)

    return img


def generate_all(output_dir="cards"):
    os.makedirs(output_dir, exist_ok=True)
    for suit in SUITS:
        for rank in RANKS:
            img   = make_card(rank, suit)
            fname = f"{rank}_of_{suit}.png"
            img.save(os.path.join(output_dir, fname))
            print(f"  saved {fname}")
    print(f"\nDone — {len(SUITS) * len(RANKS)} cards in '{output_dir}/'")


if __name__ == "__main__":
    generate_all()
