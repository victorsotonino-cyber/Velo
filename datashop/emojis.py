"""Custom Grim Market store emojis.

Use these tokens in message/embed text. Interactive component buttons/select options
should prefer Unicode or a guild-resolved Emoji object to avoid Discord 50035 errors.
"""

STORE_EMOJIS: dict[str, str] = {
    "brand": "<a:1195223795053641879:1458452930402451487>",
    "fifteen": "<:15:1459247631363473421>",
    "one": "<:1_:1458225162943074355>",
    "two": "<:2_:1459247553231982830>",
    "crown": "<:33379crownred:1459248319925714944>",
    "pepe": "<a:5dspepemuda:1458241081551622328>",
    "money_rain": "<a:93659pepemoneyrain:1467140651358359624>",
    "alliance": "<a:ALIANZA:1467147683247558678>",
    "mimir": "<a:A_mimir:1458240506793299981>",
    "admin": "<:Administracion:1453092802266136737>",
    "alert": "<a:Alerta:1453244498569199717>",
    "ani": "<a:AniGay:1453754099895107594>",
    "notice": "<:Aviso:1458240728558731297>",
    "ban": "<a:Ban:1458240463244103946>",
    "base": "<:Base:1458240419065368759>",
    "tarjeta": "<a:Tarjeta:1458240993500594228>",
    "check": "<a:checkmark:1458227574009368598>",
    "paypal": "<a:Paypal:1458240949434974360>",
    "loading": "<a:Cargando:1453113983640014860>",
    "g9": "<a:g9:1467141111708647608>",
    "x_alert": "<a:x_alert3:1458224872973930722>",
    "tarjeta_alt": "<a:tarjeta:1453373965287293009>",
    "typing": "<a:typing_animated:1458225666553020660>",
    "reward": "<a:reward:1458240286865096846>",
    "gaming": "<a:adithyangamingem1:1467140890199068675>",
    "alerta": "<a:alerta:1459248400003371255>",
}

# Compact decorative strip for branded message footers.
STORE_EMOJI_STRIP = " ".join(STORE_EMOJIS.values())
