from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

BLEU_NUIT = colors.HexColor("#17324D")
GRIS_CLAIR = colors.HexColor("#EEF3F7")


def format_ar(montant):
    return f"{montant:,}".replace(",", " ") + " Ar"


def _style_tableau():
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLEU_NUIT),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D3DC")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GRIS_CLAIR]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ])


def creer_pdf(chemin, facture, consommations, paiements):
    doc = SimpleDocTemplate(str(chemin), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title=f"Facture {facture['numero']}")
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("HOTEL MANAGER", styles["Title"]))
    elements.append(Paragraph(f"Facture {facture['numero']} - émise le {facture['date_emission']}",
                              styles["Heading2"]))
    if facture["statut"] == "annulee":
        elements.append(Paragraph("<b>FACTURE ANNULÉE</b>", styles["Heading3"]))
    elements.append(Spacer(1, 10))

    client = escape(f"{facture['nom']} {facture['prenom']}")
    elements.append(Paragraph(f"<b>Client :</b> {client}", styles["Normal"]))
    if facture["telephone"]:
        elements.append(Paragraph(f"<b>Téléphone :</b> {escape(facture['telephone'])}", styles["Normal"]))
    elements.append(Paragraph(
        f"<b>Réservation :</b> {facture['code']} - chambre {escape(facture['chambre'])}", styles["Normal"]))
    elements.append(Paragraph(
        f"<b>Séjour :</b> du {facture['date_arrivee']} au {facture['date_depart']}", styles["Normal"]))
    elements.append(Spacer(1, 16))

    d1 = datetime.strptime(facture["date_arrivee"], "%Y-%m-%d").date()
    d2 = datetime.strptime(facture["date_depart"], "%Y-%m-%d").date()
    nuits = (d2 - d1).days

    lignes = [["Désignation", "Qté", "Prix unitaire", "Total"]]
    lignes.append([f"Hébergement - chambre {facture['chambre']}", str(nuits),
                   format_ar(facture["tarif_nuit"]), format_ar(facture["total_hebergement"])])
    for c in consommations:
        lignes.append([c[2], str(c[3]), format_ar(c[4]), format_ar(c[5])])

    tableau = Table(lignes, colWidths=[8 * cm, 1.5 * cm, 3.5 * cm, 4 * cm])
    tableau.setStyle(_style_tableau())
    elements.append(tableau)
    elements.append(Spacer(1, 10))

    totaux = Table([
        ["Total hébergement", format_ar(facture["total_hebergement"])],
        ["Total services", format_ar(facture["total_services"])],
        ["Taxes", format_ar(facture["taxes"])],
        ["TOTAL À PAYER", format_ar(facture["total"])],
    ], colWidths=[13 * cm, 4 * cm], hAlign="RIGHT")
    totaux.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEABOVE", (0, -1), (-1, -1), 1, BLEU_NUIT),
    ]))
    elements.append(totaux)
    elements.append(Spacer(1, 18))

    if paiements:
        elements.append(Paragraph("Paiements reçus", styles["Heading3"]))
        lignes_p = [["Date", "Mode", "Référence", "Montant"]]
        for p in paiements:
            if p[5] == "confirme":
                lignes_p.append([p[1], p[3], p[4] or "", format_ar(p[2])])
        table_p = Table(lignes_p, colWidths=[4 * cm, 4 * cm, 5 * cm, 4 * cm])
        table_p.setStyle(_style_tableau())
        elements.append(table_p)

    elements.append(Spacer(1, 24))
    elements.append(Paragraph("Merci de votre visite.", styles["Italic"]))

    doc.build(elements)