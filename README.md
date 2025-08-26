# Safty

Script that generates a html table from an SAFT XML file, to better visualize the invoices accounting

Notes:
 - XML file needs some preparation, the invoice system products/services needs families categorization.
In the XML provided as example "saft_anonymized.xml", we can see that the ProductCode can vary, but most importantly is
that we can define what is an item or a service, so the invoice system needs to be prepared with product family categories
like as below:

    ```<ProductCode>SERVI.SOFTW.ASSIS.1</ProductCode>```

    The family here is SERVI, sub-family SOFTW, sub-sub-family ASSIS, what we need it's the family name which is SERVI.
It can be defined in the "setup" area of the script:
    ```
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
    ``` 

 - Till this version the `saft.xml` file should be in the same directory as the script with the specific
naming `saft.xml`, the user just need to run `python safty.py`, in the future the user will be able to use the command 
line to indicate the file path. 
 - As well, I plan to make this a library for a better usage.


Author: Manuel Seromenho

Date: 2018/01/30


