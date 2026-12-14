from __future__ import annotations

import logging

import discord
from discord.ext import commands

from datashop.emojis import STORE_EMOJIS as E
from datashop.respond import send_context
from datashop.storage import get_guild_data, set_guild_data
from datashop.theme import BRAND_NAME, THEME_COLOR_HEX

log = logging.getLogger("datashop.verification")

VERIFICATION_CUSTOM_ID = "grim-market:verification:verify"


def _settings(guild_id: int) -> dict:
    value = get_guild_data("settings.json", guild_id, {})
    return value if isinstance(value, dict) else {}


def _role_is_safe_for_verification(role: discord.Role) -> bool:
    """A verification role must not grant moderation or server-management powers."""
    permissions = role.permissions
    return not (
        role.is_default()
        or role.managed
        or permissions.administrator
        or permissions.manage_guild
        or permissions.manage_roles
        or permissions.manage_channels
        or permissions.manage_messages
        or permissions.kick_members
        or permissions.ban_members
        or permissions.moderate_members
        or permissions.manage_webhooks
    )


def _bot_can_assign_role(guild: discord.Guild, role: discord.Role) -> bool:
    me = guild.me
    return bool(
        me
        and me.guild_permissions.manage_roles
        and role < me.top_role
        and not role.managed
    )


class VerificationPanelView(discord.ui.View):
    """Persistent one-button verification panel."""

    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Verificarme",
        emoji=discord.PartialEmoji.from_str(E["check"]),
        style=discord.ButtonStyle.success,
        custom_id=VERIFICATION_CUSTOM_ID,
        row=0,
    )
    async def verify_button(
        self,
        interaction: discord.Interaction,
        _button: discord.ui.Button,
    ) -> None:
        guild = interaction.guild
        member = interaction.user
        if guild is None or not isinstance(member, discord.Member):
            await interaction.response.send_message(
                "Este botón solo funciona dentro del servidor.",
                ephemeral=True,
            )
            return

        try:
            settings = _settings(guild.id)
        except (RuntimeError, ValueError):
            log.exception("No se pudo leer la configuración de verificación del servidor %s", guild.id)
            await interaction.response.send_message(
                f"{E['alert']} No pude consultar la verificación. Avisa al equipo de GRIM MARKET.",
                ephemeral=True,
            )
            return

        if settings.get("verification_disabled", False):
            await interaction.response.send_message(
                f"{E['notice']} La verificación está temporalmente desactivada. Contacta con el Staff.",
                ephemeral=True,
            )
            return

        try:
            role_id = int(settings.get("verified_role_id", 0))
        except (TypeError, ValueError):
            role_id = 0
        role = guild.get_role(role_id) if role_id else None
        if role is None:
            await interaction.response.send_message(
                f"{E['alert']} El rol de verificado no está configurado. Avisa a un administrador.",
                ephemeral=True,
            )
            return

        if role in member.roles:
            await interaction.response.send_message(
                f"{E['check']} ¡Ya estás verificado en **{BRAND_NAME}**!",
                ephemeral=True,
            )
            return

        if not _role_is_safe_for_verification(role) or not _bot_can_assign_role(guild, role):
            await interaction.response.send_message(
                f"{E['x_alert']} No puedo asignar el rol. El Staff debe revisar los permisos y la jerarquía del bot.",
                ephemeral=True,
            )
            return

        try:
            await member.add_roles(role, reason=f"Verificación de {BRAND_NAME} mediante panel")
        except discord.Forbidden:
            await interaction.response.send_message(
                f"{E['x_alert']} No tengo permisos para asignarte el rol. Avisa al Staff.",
                ephemeral=True,
            )
            return
        except discord.HTTPException:
            log.exception("No se pudo verificar al miembro %s en el servidor %s", member.id, guild.id)
            await interaction.response.send_message(
                f"{E['alert']} Ocurrió un error al verificarte. Inténtalo de nuevo más tarde.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            f"{E['check']} ¡Verificación completada! Bienvenido/a a **{BRAND_NAME}**. Ya tienes acceso al servidor.",
            ephemeral=True,
        )


class Verification(commands.Cog):
    """Panel persistente de verificación para miembros de GRIM MARKET."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def cog_load(self) -> None:
        # A static custom_id and timeout=None allow old panels to keep working after restarts.
        self.bot.add_view(VerificationPanelView())

    async def _publish_panel(
        self,
        ctx: commands.Context,
        channel: discord.TextChannel,
        role: discord.Role,
    ) -> None:
        guild = ctx.guild
        if guild is None:
            await send_context(ctx, "Este comando solo se puede usar dentro de un servidor.")
            return

        me = guild.me
        permissions = channel.permissions_for(me) if me else None
        if permissions is None or not permissions.send_messages or not permissions.embed_links:
            await send_context(
                ctx,
                f"{E['alert']} Necesito permisos para enviar mensajes e insertar enlaces en {channel.mention}.",
                ephemeral=ctx.interaction is not None,
            )
            return

        embed = discord.Embed(
            title=f"{E['brand']} {E['crown']} {BRAND_NAME} | VERIFICACIÓN",
            description=(
                f"{E['notice']} **¡Bienvenido/a a {BRAND_NAME}!**\n"
                "Para obtener acceso completo al servidor, completa la verificación con el botón de abajo.\n\n"
                f"{E['check']} **Un solo paso:** pulsa **Verificarme**.\n"
                f"{E['alliance']} El bot te asignará automáticamente el rol {role.mention}.\n"
                f"{E['mimir']} Si tienes algún problema, contacta con el equipo de soporte."
            ),
            color=discord.Color.from_str(THEME_COLOR_HEX),
            timestamp=discord.utils.utcnow(),
        )
        embed.add_field(
            name=f"{E['reward']} VENTAJAS DE VERIFICARTE",
            value=(
                f"{E['one']} Acceso a los canales para miembros.\n"
                f"{E['two']} Noticias, novedades y promociones.\n"
                f"{E['money_rain']} Sorteos y actividades de la comunidad."
            ),
            inline=False,
        )
        embed.add_field(
            name=f"{E['typing']} ¿CÓMO VERIFICARTE?",
            value=(
                f"{E['one']} Pulsa el botón **Verificarme**.\n"
                f"{E['two']} Espera la confirmación del bot.\n"
                f"{E['check']} ¡Listo! Tu rol se asignará automáticamente."
            ),
            inline=False,
        )
        embed.add_field(
            name=f"{E['x_alert']} IMPORTANTE",
            value=(
                "Nunca compartas contraseñas, códigos de acceso ni datos personales. "
                "La verificación oficial se realiza únicamente con el botón de este panel."
            ),
            inline=False,
        )
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        embed.set_footer(text=f"{E['brand']} {BRAND_NAME} • Sistema oficial de verificación")

        try:
            await channel.send(
                embed=embed,
                view=VerificationPanelView(),
                allowed_mentions=discord.AllowedMentions.none(),
            )
        except discord.Forbidden:
            await send_context(
                ctx,
                f"{E['x_alert']} No tengo permiso para publicar el panel en {channel.mention}.",
                ephemeral=ctx.interaction is not None,
            )
            return
        except discord.HTTPException:
            log.exception("No se pudo publicar el panel de verificación en %s", channel.id)
            await send_context(
                ctx,
                f"{E['alert']} No pude publicar el panel. Revisa los permisos e inténtalo de nuevo.",
                ephemeral=ctx.interaction is not None,
            )
            return

        await send_context(
            ctx,
            f"{E['check']} Panel de verificación publicado en {channel.mention}.",
            ephemeral=ctx.interaction is not None,
        )

    @commands.hybrid_group(
        name="verify",
        aliases=["verificacion", "verificación"],
        description="Configura y administra la verificación de GRIM MARKET.",
        invoke_without_command=True,
    )
    @commands.guild_only()
    async def verify(self, ctx: commands.Context) -> None:
        await send_context(
            ctx,
            "Comandos: !verify setup @rol-verificado [#canal], !verify panel [#canal], !verify status y !verify off.",
            ephemeral=ctx.interaction is not None,
        )

    @verify.command(name="setup", description="Configura el rol y publica el panel de verificación.")
    @commands.guild_only()
    async def verify_setup(
        self,
        ctx: commands.Context,
        role: discord.Role,
        channel: discord.TextChannel | None = None,
    ) -> None:
        if not isinstance(ctx.author, discord.Member) or not ctx.author.guild_permissions.manage_guild:
            await send_context(ctx, f"{E['alert']} Necesitas el permiso Gestionar servidor para configurar la verificación.")
            return
        if not _role_is_safe_for_verification(role):
            await send_context(
                ctx,
                f"{E['x_alert']} Elige un rol básico, sin permisos de administración o moderación.",
                ephemeral=ctx.interaction is not None,
            )
            return
        if not _bot_can_assign_role(ctx.guild, role):
            await send_context(
                ctx,
                f"{E['alert']} Necesito Gestionar roles y mi rol más alto debe estar por encima de {role.mention}.",
                ephemeral=ctx.interaction is not None,
            )
            return

        destination = channel or (ctx.channel if isinstance(ctx.channel, discord.TextChannel) else None)
        if destination is None:
            await send_context(ctx, f"{E['alert']} Indica un canal de texto para publicar el panel.")
            return

        settings = _settings(ctx.guild.id)
        settings["verified_role_id"] = role.id
        settings["verification_channel_id"] = destination.id
        settings["verification_disabled"] = False
        try:
            set_guild_data("settings.json", ctx.guild.id, settings)
        except RuntimeError:
            log.exception("No se pudo guardar el rol de verificación del servidor %s", ctx.guild.id)
            await send_context(ctx, f"{E['x_alert']} No pude guardar la configuración. Revisa el almacenamiento.")
            return

        await self._publish_panel(ctx, destination, role)

    @verify.command(name="panel", description="Vuelve a publicar el panel con la configuración guardada.")
    @commands.guild_only()
    async def verify_panel(
        self,
        ctx: commands.Context,
        channel: discord.TextChannel | None = None,
    ) -> None:
        if not isinstance(ctx.author, discord.Member) or not ctx.author.guild_permissions.manage_guild:
            await send_context(ctx, f"{E['alert']} Necesitas el permiso Gestionar servidor.")
            return
        settings = _settings(ctx.guild.id)
        try:
            role_id = int(settings.get("verified_role_id", 0))
        except (TypeError, ValueError):
            role_id = 0
        role = ctx.guild.get_role(role_id) if role_id else None
        if role is None:
            await send_context(ctx, f"{E['alert']} Primero configura un rol con !verify setup @rol-verificado.")
            return
        channel_id = settings.get("verification_channel_id")
        try:
            saved_channel = ctx.guild.get_channel(int(channel_id)) if channel_id else None
        except (TypeError, ValueError):
            saved_channel = None
        destination = channel or (saved_channel if isinstance(saved_channel, discord.TextChannel) else None)
        destination = destination or (ctx.channel if isinstance(ctx.channel, discord.TextChannel) else None)
        if destination is None:
            await send_context(ctx, f"{E['alert']} No encontré un canal válido para el panel.")
            return
        settings["verification_channel_id"] = destination.id
        settings["verification_disabled"] = False
        set_guild_data("settings.json", ctx.guild.id, settings)
        await self._publish_panel(ctx, destination, role)

    @verify.command(name="status", description="Muestra el estado de la verificación.")
    @commands.guild_only()
    async def verify_status(self, ctx: commands.Context) -> None:
        settings = _settings(ctx.guild.id)
        role_id = settings.get("verified_role_id")
        channel_id = settings.get("verification_channel_id")
        try:
            role = ctx.guild.get_role(int(role_id)) if role_id else None
        except (TypeError, ValueError):
            role = None
        try:
            channel = ctx.guild.get_channel(int(channel_id)) if channel_id else None
        except (TypeError, ValueError):
            channel = None
        enabled = bool(role) and not settings.get("verification_disabled", False)
        embed = discord.Embed(
            title=f"{E['brand']} {BRAND_NAME} | ESTADO DE VERIFICACIÓN",
            color=discord.Color.from_str(THEME_COLOR_HEX),
        )
        embed.add_field(name="Estado", value=f"{E['check']} Activo" if enabled else f"{E['alert']} Sin configurar o desactivado", inline=True)
        embed.add_field(name="Rol verificado", value=role.mention if role else "No configurado", inline=True)
        embed.add_field(name="Canal del panel", value=channel.mention if isinstance(channel, discord.TextChannel) else "No configurado", inline=True)
        await send_context(ctx, embed=embed, ephemeral=ctx.interaction is not None)

    @verify.command(name="off", description="Desactiva temporalmente el botón de verificación.")
    @commands.guild_only()
    async def verify_off(self, ctx: commands.Context) -> None:
        if not isinstance(ctx.author, discord.Member) or not ctx.author.guild_permissions.manage_guild:
            await send_context(ctx, f"{E['alert']} Necesitas el permiso Gestionar servidor.")
            return
        settings = _settings(ctx.guild.id)
        settings["verification_disabled"] = True
        try:
            set_guild_data("settings.json", ctx.guild.id, settings)
        except RuntimeError:
            await send_context(ctx, f"{E['x_alert']} No pude guardar el cambio.")
            return
        await send_context(ctx, f"{E['check']} La verificación quedó desactivada. Usa !verify panel para reactivarla.")


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Verification(bot))
