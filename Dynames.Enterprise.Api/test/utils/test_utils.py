import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import unittest
from lib.utils.utils import camel_to_snake, verify_phone_number, verify_email
from io import BytesIO
import csv
from openpyxl import Workbook
from lib.utils.utils import read_content
from loguru import logger

class TestUtils(unittest.TestCase):

    def test_camel_to_snake(self):
        self.assertEqual(camel_to_snake("camelCase"), "camel_case")
        self.assertEqual(camel_to_snake("CamelCase"), "camel_case")
        self.assertEqual(camel_to_snake("CamelCaseWithMultipleHumps"), "camel_case_with_multiple_humps")
        self.assertEqual(camel_to_snake("already_snake_case"), "already_snake_case")
        self.assertEqual(camel_to_snake("with123Numbers"), "with123_numbers")
        self.assertEqual(camel_to_snake("with__double__underscores"), "with__double__underscores")

    def test_verify_phone_number(self):
        self.assertTrue(verify_phone_number("+14155552671"))  # Valid US number
        self.assertTrue(verify_phone_number("+442071838750"))  # Valid UK number
        self.assertTrue(verify_phone_number("+919876543210"))  # Valid Indian number
        self.assertFalse(verify_phone_number("1234567890"))    # Invalid number
        self.assertFalse(verify_phone_number("abc"))           # Invalid number
        self.assertFalse(verify_phone_number("+1234567890"))   # Invalid country code

    def test_verify_email(self):
        self.assertTrue(verify_email("test@example.com"))
        self.assertTrue(verify_email("user.name+tag+sorting@example.com"))
        self.assertTrue(verify_email("user@sub.example.com"))
        # self.assertTrue(verify_email("user@[IPv6:2001:db8::1]"))
        self.assertFalse(verify_email("plainaddress"))
        self.assertFalse(verify_email("@missingusername.com"))
        self.assertFalse(verify_email("username@.com"))
        self.assertFalse(verify_email("username@com"))
        self.assertFalse(verify_email("username@domain..com"))



class TestReadContent(unittest.TestCase):
    def setUp(self):
        logger.disabled = True  # Disable logging to avoid interference with test output

    def test_read_excel(self):
        # create example of excel file
        wb = Workbook()
        ws = wb.active
        ws.append(['Header1', 'Header2'])
        ws.append(['Value1', 'Value2'])
        ws.append(['Value3', 'Value4'])
        ws.append(['Value5', 'Value6'])
        ws.append(['Value7', 'Value8'])
        ws.append(['Value9', 'Value10'])

        # save the workbook to a byte stream
        excel_bytes = BytesIO()
        wb.save(excel_bytes)
        excel_bytes.seek(0)

        # read the content
        result = read_content(excel_bytes.getvalue(), 'example.xlsx', min_row=5)
        expected = [['Value7', 'Value8'], ['Value9', 'Value10']]
        self.assertEqual(result, expected)

    def test_read_csv_utf8(self):
        # create an example file of csv encoding utf8
        csv_data = """Header1,Header2
Value1,Value2
Value3,Value4
Value5,Value6
Value7,Value8
Value9,Value10
"""
        csv_bytes = csv_data.encode('utf-8')

        # read the content
        result = read_content(csv_bytes, 'example.csv', min_row=5)
        expected = [['Value7', 'Value8'], ['Value9', 'Value10']]
        self.assertEqual(result, expected)

    def test_read_csv_gbk(self):
        # create an example file of csv encoding gbk
        csv_data = """Header1,Header2
Value1,Value2
Value3,Value4
Value5,Value6
Value7,Value8
Value9,Value10
"""
        csv_bytes = csv_data.encode('gbk')

        # read the content
        result = read_content(csv_bytes, 'example.csv', min_row=5)
        expected = [['Value7', 'Value8'], ['Value9', 'Value10']]
        self.assertEqual(result, expected)

    def test_read_csv_no_data(self):
        # create an example of file without enough data
        csv_data = """Header1,Header2
            Value1,Value2
            Value3,Value4
            """
        csv_bytes = csv_data.encode('utf-8')

        # read the content and catch the exception
        with self.assertRaises(ValueError) as context:
            read_content(csv_bytes, 'example.csv', min_row=5)
        self.assertEqual(str(context.exception), "there is no data in the file from line 5 onwards")

    def test_read_unsupported_file_type(self):
        # Create an example file (unsupported file type)
        file_data = b"Invalid file content"

        # read the content and catch the exception
        with self.assertRaises(ValueError) as context:
            read_content(file_data, 'example.txt', min_row=5)
        self.assertEqual(str(context.exception), "Unsupported file type, please upload an Excel or CSV file")


if __name__ == '__main__':
    unittest.main()