# utils/excel_import.py
import openpyxl
from app.models.customer import Customer, Tag
from app.extensions import db
from app.utils.parse import parse_tags

def import_customers_from_excel(file_path):
    wb = openpyxl.load_workbook(file_path)
    sheet = wb.active

    total, success, duplicates = 0, 0, 0

    for i, row in enumerate(sheet.iter_rows(min_row=2, values_only=True)):
        name, email, tags_str = row[:3]
        total += 1

        if not name or not email:
            continue

        if Customer.query.filter_by(email=email).first():
            duplicates += 1
            continue

        customer = Customer(name=name.strip(), email=email.strip())
        tag_names = parse_tags(tags_str or "")

        tag_objs = []



        #保证标签值一定是字符串
        for tname in tag_names:
            if not tname:  # 空的直接跳过
                continue
            if isinstance(tname, (list, tuple)):  # Excel单元格中可能嵌套列表
                tname = ",".join(map(str, tname))
            tname = str(tname).strip()

            # 跳过空标签
            if not tname:
                continue

            tag = Tag.query.filter_by(name=tname).first()
            if not tag:
                tag = Tag(name=tname)
                db.session.add(tag)
            tag_objs.append(tag)

    db.session.commit()
    return {"total": total, "success": success, "duplicates": duplicates}
