"""
客户管理模块主要是对客户表进行增删改查
"""

from flask import render_template,Blueprint,request,redirect,url_for,flash
from flask_login import LoginManager,login_required
from app.extensions import db
from app.models.customer import Customer,Tag
from app.utils import parse

#定义蓝图
customer_bp = Blueprint('customer',__name__,url_prefix='/customers')



#客户列表获取
#含有分页功能，按照标签进行搜索
@customer_bp.route('/',methods=['GET'])
@login_required
def list_customers():
    #关键字、标签、分页三个数据，用于查询
    #查询的用户数据

    keyword = request.args.get('keyword','')
    tag_filter = request.args.get('tag',None)
    page = request.args.get('page',1,type=int)

    #查询出用户基础数据，后面进行过滤
    query = Customer.query

    #条件过滤---按照关键字查询
    if keyword:
        query = query.filter((Customer.name.like(f"%{keyword}%")) | (Customer.email.like(f"%{keyword}%")))

    #条件过滤---按照标签进行筛选
    if tag_filter:
        query = query.join(Customer.tags).filter(Tag.name==tag_filter)

    # 分页
    pagination = query.order_by(Customer.created_at.desc()).paginate(page=page, per_page=3, error_out=False)
    customers = pagination.items

    #将数据返回到前端
    all_tags = Tag.query.all()

    return render_template(
        'customer_list.html',
        customers = customers,
        pagination = pagination,
        keyword=keyword,
        tag_filter=tag_filter,
        all_tags=all_tags
    )



#增加用户
#普通用户和管理员都有权限，需要进行登录

@customer_bp.route('/add',methods=['GET','POST'])
@login_required
def add_customer():

    #检查请求方法,如果是POST请求，直接获取数据
    if request.method == "POST":
        name = request.form.get('name')
        email = request.form.get('email')
        tags_str = request.form.get('tags','')

        #数据校验

        #检查是否为空
        if not all([name,email]):
            flash('名称和有限是必填项','danger')
            return render_template('customer_add.html')

        #检查邮箱是否重复
        if Customer.query.filter_by(email=email).first():
            flash('该邮箱已经存在，请更换邮箱','danger')
            return render_template('customer_add.html')


        #将数据存储到数据表中

        customer = Customer(name=name,email=email)
        #将列表解析为字符串，存储到数据库
        customer.tags = parse.parse_tags(tags_str)
        db.session.add(customer)
        db.session.commit()

        return redirect(url_for('customer.list_customers'))


    #GET请求，我们返回HTML页面
    return render_template('customer_add.html')



#编辑用户
@customer_bp.route('/edit/<int:customer_id>/',methods=['GET','POST'])
@login_required

def edit_customer(customer_id):
    #支持修改姓名、标签，邮箱不可以进行修改
    customer = Customer.query.get_or_404(customer_id)

    if request.method == "POST":
        name = request.form.get('name')
        tags = request.form.get('tags','')

        customer.name=name
        customer.tags=parse.parse_tags(tags)

        #提交修改
        db.session.commit()

        flash('修改成功','success')

        #重定向到首页
        #和django不同的是，Flask不使用路由完成重定向，而是通过函数的名字实现重定向，类似于django的reverse()
        #反向解析
        return redirect(url_for('customer.list_customers'))

    #获得标签字符串
    tag_str = ','.join([t.name for t in customer.tags])
    return render_template('customer_edit.html',customer=customer,tag_str=tag_str)



#删除用户
#根据用户id进行删除

@customer_bp.route('/delete/<int:id>',methods=['POST','GET'])
@login_required
def delete_customer(id):
    #查询出要被删除的用户
    customer = Customer.query.get_or_404(id)

    db.session.delete(customer)
    db.session.commit()
    flash('删除成功！','info')
    return redirect(url_for('customer.list_customers'))


from app.utils.parse import parse_tags
from sqlalchemy.exc import IntegrityError
import pandas as pd


#上传变量和文件尾缀
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"xls", "xlsx"}


def allowed_file(filename):
    """检查文件是否为Excel格式"""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS




#导入Excel表格数据函数
@customer_bp.route("/import_excel", methods=["GET", "POST"])
@login_required
def import_customers_excel():
    if request.method == "POST":
        file = request.files.get("file")

        #检查文件
        if not file or file.filename == "":
            flash("请选择一个Excel文件", "danger")
            return redirect(request.url)
        if not allowed_file(file.filename):
            flash("仅支持xls或xlsx格式文件", "danger")
            return redirect(request.url)

        try:
            #读取Excel内容
            df = pd.read_excel(file)
        except Exception as e:
            flash(f"读取Excel文件失败: {str(e)}", "danger")
            return redirect(request.url)

        #校验必要字段
        if "name" not in df.columns or "email" not in df.columns:
            flash("缺少必要字段 name 和 email", "danger")
            return redirect(request.url)

        imported, duplicates = 0, 0

        #遍历Excel每一行
        for _, row in df.iterrows():
            name = str(row["name"]).strip()
            email = str(row["email"]).strip()
            tags_str = str(row.get("tags", "")).strip()

            if not name or not email:
                continue

            # 检查邮箱是否已存在
            existing = Customer.query.filter_by(email=email).first()
            if existing:
                duplicates += 1
                continue

            # 解析标签
            tag_names = parse_tags(tags_str)
            tag_objs = []
            for tname in tag_names:
                tag = Tag.query.filter_by(name=tname).first()
                if not tag:
                    tag = Tag(name=tname)
                    db.session.add(tag)
                tag_objs.append(tag)

            # 创建客户实例
            customer = Customer(name=name, email=email, tags=tag_objs)

            try:
                db.session.add(customer)
                db.session.commit()
                imported += 1
            except IntegrityError:
                db.session.rollback()

        flash(f"导入完成：成功 {imported} 条，重复 {duplicates} 条", "success")
        return redirect(url_for("customer.list_customers"))

    # GET 请求返回上传页面
    return render_template("customer_import.html")







































































