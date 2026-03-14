import discord
from discord.ext import commands
import pyotp
import re
import os

# Token definido como variável de ambiente (Railway)
BOT_TOKEN = os.getenv("BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


# ---------- Modal (popup) para digitar a chave 2FA ----------
class Modal2FA(discord.ui.Modal, title="Autenticação 2FA"):
    chave = discord.ui.TextInput(
        label="Digite sua chave 2FA",
        placeholder="Exemplo: JBSW Y3DP EHPK 3PXP",
        required=True,
        max_length=64,
    )

    async def on_submit(self, interaction: discord.Interaction):
        # Remove espaços e converte para maiúsculas
        secret = re.sub(r"\s+", "", self.chave.value).upper()

        try:
            totp = pyotp.TOTP(secret)
            code = totp.now()

            embed = discord.Embed(
                title="🔐 Código 2FA Gerado",
                color=discord.Color.green(),
            )
            embed.add_field(name="Código", value=f"```{code}```", inline=False)
            embed.add_field(
                name="⚠️ Atenção",
                value="Esta mensagem some em **5 minutos**. Nunca compartilhe sua chave 2FA com ninguém!",
                inline=False,
            )
            embed.set_footer(text="2FA Security System")

            # Resposta visível SOMENTE para o usuário que pediu (some após 5 minutos)
            await interaction.response.send_message(embed=embed, ephemeral=True, delete_after=300)

        except Exception:
            await interaction.response.send_message(
                "❌ Chave 2FA inválida. Verifique e tente novamente.",
                ephemeral=True,
            )


# ---------- View com os botões ----------
class View2FA(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)  # Botões persistentes

    @discord.ui.button(
        label="🔑 Pegar Código 2FA",
        style=discord.ButtonStyle.primary,
        custom_id="btn_get_2fa",
    )
    async def pegar_codigo(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(Modal2FA())

    @discord.ui.button(
        label="❓ Pedir Ajuda",
        style=discord.ButtonStyle.secondary,
        custom_id="btn_help",
    )
    async def pedir_ajuda(self, interaction: discord.Interaction, button: discord.ui.Button):
        ajuda = (
            "**Como usar o gerador 2FA:**\n\n"
            "1️⃣ Clique em **Pegar Código 2FA**\n"
            "2️⃣ Insira sua chave 2FA secreta no campo que aparecer\n"
            "3️⃣ Receba seu código de autenticação temporário\n\n"
            "⚠️ **Nunca compartilhe sua chave 2FA com ninguém!**\n"
            "O código gerado é válido por apenas **30 segundos**."
        )
        await interaction.response.send_message(ajuda, ephemeral=True)


# ---------- Comando para postar a embed principal ----------
@bot.command(name="setup2fa")
@commands.has_permissions(administrator=True)
async def setup_2fa(ctx: commands.Context):
    """Posta a mensagem com os botões de 2FA no canal atual."""
    embed = discord.Embed(
        title="Como usar o gerador 2FA",
        color=0xF4A900,  # Laranja do exemplo
    )
    embed.add_field(
        name="",
        value=(
            "**1** Clique no botão abaixo para gerar o código 2FA\n"
            "**2** Insira sua chave 2FA secreta\n"
            "**3** Receba seu código de autenticação temporário"
        ),
        inline=False,
    )
    embed.add_field(
        name="",
        value="⚠️ **Nunca compartilhe sua chave 2FA com ninguém!**",
        inline=False,
    )
    embed.set_footer(text="2FA Security System")

    await ctx.send(embed=embed, view=View2FA())
    await ctx.message.delete()  # Apaga o comando !setup2fa do chat


# ---------- Recarregar views ao reiniciar o bot ----------
@bot.event
async def on_ready():
    bot.add_view(View2FA())  # Registra a view persistente
    print(f"✅ Bot conectado como {bot.user} ({bot.user.id})")


bot.run(BOT_TOKEN)