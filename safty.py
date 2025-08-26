# -*- coding: utf-8 -*-
import re
import urllib.request
import xml.etree.ElementTree as Et

# I'm using pprint for a better visual while debugging
# PP = pprint.PrettyPrinter(indent=4, depth=6)

# Setup
SERVICES_CATEGORY = "SERVI"
FULL_YEAR = {
        "01": "Janeiro",
        "02": "Fevereiro",
        "03": "Março",
        "04": "Abril",
        "05": "Maio",
        "06": "Junho",
        "07": "Julho",
        "08": "Agosto",
        "09": "Setembro",
        "10": "Outubro",
        "11": "Novembro",
        "12": "Dezembro",
    }
SAFT_FILE_NAME = "saft.xml"
HTML_FILE_NAME = "index.html"


def get_month(start_date):
    return FULL_YEAR[start_date]


def tags_to_dict(elem, tags_list):
    d = {}
    for tag in tags_list:
        d[tag] = elem.find(tag).text
    return d


class Safty(object):
    invoices = []
    root = None
    services_total = 0
    products_total = 0
    total = 0

    def load_file(self, filename):
        with open(filename, encoding="cp1252") as f:
            xmlstring = f.read()

        xmlstring = re.sub('\\sxmlns="[^"]+"', "", xmlstring, count=1)

        self.root = Et.fromstring(xmlstring)

    def load_url(self, url):
        response = urllib.request.urlopen(url)
        xmlstring = response.read()  # a `bytes` object
        xmlstring = xmlstring.decode("cp1252")

        xmlstring = re.sub('\\sxmlns="[^"]+"', "", xmlstring, count=1)

        self.root = Et.fromstring(xmlstring)

    def process_invoices(self):
        invoices_xml = (
            self.root.find("SourceDocuments").find("SalesInvoices").findall("Invoice")
        )

        for invoice_elem in invoices_xml:
            invoice_dict = tags_to_dict(
                invoice_elem, ["InvoiceDate", "InvoiceNo", "InvoiceType"]
            )
            invoice_dict["DocumentStatus"] = tags_to_dict(
                invoice_elem.find("DocumentStatus"),
                ["InvoiceStatus", "InvoiceStatusDate", "SourceID", "SourceBilling"],
            )

            invoice_dict["Lines"] = []
            invoice_dict["services_total"] = 0
            invoice_dict["products_total"] = 0
            invoice_dict["total"] = 0

            if not invoice_dict["DocumentStatus"]["InvoiceStatus"] == "A":
                lines_xml = invoice_elem.findall("Line")
                for line_elem in lines_xml:
                    line_dict = tags_to_dict(
                        line_elem,
                        [
                            "LineNumber",
                            "ProductCode",
                            "ProductDescription",
                            "Quantity",
                            "UnitOfMeasure",
                            "UnitPrice",
                            "TaxPointDate",
                            "Description",
                        ],
                    )
                    line_dict["Tax"] = tags_to_dict(
                        line_elem.find("Tax"),
                        ["TaxType", "TaxCountryRegion", "TaxCode", "TaxPercentage"],
                    )

                    quantity = float(line_dict["Quantity"])
                    price = float(line_dict["UnitPrice"])
                    tax_percentage = float(line_dict["Tax"]["TaxPercentage"])
                    total = quantity * price * ((tax_percentage / 100) + 1)
                    line_dict["Total"] = total

                    if (
                        line_dict["UnitOfMeasure"].lower() == "hora"
                        or line_dict["ProductCode"][:5] == SERVICES_CATEGORY
                    ):
                        invoice_dict["services_total"] += line_dict["Total"]
                    elif (
                        line_dict["UnitOfMeasure"].lower() == "uni"
                        or line_dict["UnitOfMeasure"].lower() == "unidade"
                    ):
                        invoice_dict["products_total"] += line_dict["Total"]

                    invoice_dict["Lines"].append(line_dict)

            invoice_dict["total"] = (
                invoice_dict["services_total"] + invoice_dict["products_total"]
            )
            self.invoices.append(invoice_dict)

    def calculate_total(self):
        for invoice in self.invoices:
            invoice_type = invoice["InvoiceType"]
            if invoice["DocumentStatus"]["InvoiceStatus"].lower() == "n":
                if invoice_type == "NC":
                    self.services_total -= invoice["services_total"]
                    self.products_total -= invoice["products_total"]
                else:
                    self.services_total += invoice["services_total"]
                    self.products_total += invoice["products_total"]

        self.total = self.services_total + self.products_total

    def save_to_html(self, filename):
        self.invoices = sorted(self.invoices, key=lambda k: k["InvoiceDate"])

        date = self.root.find("Header").find("StartDate").text
        year = date[0:4]
        month = date[5:7]
        print(month)
        month = get_month(month)

        html_str = """

        <html lang="pt-PT"><head>
        <body>

        <p align="center">{} {}</p>
        """.format(year, month)

        html_str += """
            <table align="center" border="1">
                <tr>
                   <th>Data</th>
                   <th>Tipo</th>
                   <th>Num Fatura</th>
                   <th>Venda</th>
                   <th>Serviço</th>
                   <th>Total</th>
                </tr>
        """
        for invoice in self.invoices:
            if invoice["DocumentStatus"]["InvoiceStatus"] == "A":
                row_color = "<tr style='background-color: red'>"
            else:
                row_color = "<tr style='background-color: white'>"
            html_str = (
                html_str
                + """{}
                <td>{}</td>
                <td>{}</td>
                <td>{}</td>
                <td align="right">{:0.2f}</td>
                <td align="right">{:0.2f}</td>
                <td align="right">{:0.2f}</td>
            </tr>
            """.format(
                    row_color,
                    invoice["InvoiceDate"],
                    invoice["InvoiceType"],
                    invoice["InvoiceNo"],
                    invoice["products_total"],
                    invoice["services_total"],
                    invoice["total"],
                )
            )

        html_str += """
            <tr>
                <td></td>
                <td></td>
                <td>Total:</td>
                <td align="right">{:0.2f}</td>
                <td align="right">{:0.2f}</td>
                <td align="right">{:0.2f}</td>
            </tr>
        """.format(self.products_total, self.services_total, self.total)
        html_str += "</table></body>"
        inv_file = open(filename, "w")
        inv_file.write(html_str)
        inv_file.close()


m = Safty()

m.load_file(SAFT_FILE_NAME)
m.process_invoices()
m.calculate_total()
m.save_to_html(HTML_FILE_NAME)
