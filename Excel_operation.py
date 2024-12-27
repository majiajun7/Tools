import openpyxl


class ExcelOperation:
    """Excel操作类"""
    def __init__(self, filename, sheetname):
        self.book = openpyxl.load_workbook(filename)
        self.sheet = self.book[sheetname]
        self.filename = filename

    def read_excel(self, row, column):
        cell = self.sheet.cell(row, column)
        # print(cell.value)
        return cell.value

    def write_excel(self, row, column, text):
        sheet = self.book.active
        sheet.cell(row, column).value = text
        self.book.save(self.filename)


if __name__ == "__main__":
    excel = ExcelOperation("test.xlsx", "Sheet1")
    excel.write_excel(1, 1, "123")
    excel.read_excel(1, 1)
