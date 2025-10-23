import time
from flask import render_template,redirect,Blueprint,request,flash,url_for
from flask_login import login_required
from app.models.customer import *
from app.models.email_task import *
from app.models.email_log import *
from app.models.user import *
from datetime import datetime



email_bp = Blueprint('email',__name__,url_prefix='/email')

#本质上就是对邮箱任务表进行增删改查
#邮件任务列表，展示已经发送的邮件及其状态
@email_bp.route('/',methods=['GET'])
@login_required
def list_tasks():
    tasks = EmailTask.query.order_by(EmailTask.created_at.desc()).all()
    return render_template('email_task_list.html',tasks=tasks)


# 邮件推广任务创建页面
@email_bp.route('/create', methods=['GET'])
@login_required
def create_task_page():
    """展示创建邮件任务页面"""
    tags = Tag.query.all()
    return render_template('email_task_create.html', tags=tags)





#邮件推广
@email_bp.route('/create',methods=['GET','POST'])
@login_required
def create_task():
    #获取表单数据
    if request.method == "POST":
        #获取name 主题 内容 标签
        name = request.form.get('name')
        subject = request.form.get('subject')
        content = request.form.get('content')
        tag_filter = request.form.get('tag_filter','')

        #检查表单数据
        if not all([subject,content]):
            flash('邮件主题或内容不能为空','warning')


        #组织数据，存储到数据库
        task = EmailTask(
            name=name or f"推广任务-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            subject=subject,
            content=content,
            tag_filter=tag_filter
        )

        #这个db，它是公共的工具，适用于所有的模型操作
        db.session.add(task)
        db.session.commit()

        flash("推广任务创建成功！", "success")
        return redirect(url_for('email.list_tasks'))


    #GET请求
    tags = Tag.query.all()

    #对于函数  render_template(),模板变量直接指定即可
    return render_template('email_task_list.html',tags=tags)





#任务详情
@email_bp.route('/<int:id>',methods=['GET'])
@login_required
def task_detail(id):

    #将模型实例直接返回到前端网页，可以直接使用这个记录
    task = EmailTask.query.get_or_404(id)   #参数只能是  id  ,不能是 id = id
    return render_template('email_task_detail.html',task=task)





#模拟发送任务
@email_bp.route('/send/<int:id>', methods=['POST'])
@login_required
def send_task(id):
    task = EmailTask.query.get_or_404(id)

    # 更新状态为 "发送中"
    task.status = TaskStatus.running
    db.session.commit()

    tag_filter = task.tag_filter
    query = Customer.query

    if tag_filter:
        query = query.join(Customer.tags).filter(Tag.name == tag_filter)

    customers = query.all()

    total = len(customers)
    success = 0
    fail = 0

    for c in customers:
        # 检查黑名单
        if EmailBlacklist.query.filter_by(email=c.email).first():
            print(f"❌ 跳过黑名单邮箱：{c.email}")
            continue

        # 模拟发送邮件
        try:
            # 变量替换
            subject = task.subject.replace("{name}", c.name)
            content = task.content.replace("{name}", c.name)

            print(f"📧 模拟发送邮件给：{c.email}")
            print(f"主题：{subject}")
            print(f"内容：{content}")
            print("-" * 50)

            success += 1
        except Exception as e:
            print(f"发送失败：{c.email}, 错误：{e}")
            fail += 1

    # 更新统计数据
    task.total_count = total
    task.success_count = success
    task.fail_count = fail
    task.status = TaskStatus.completed
    db.session.commit()

    flash(f"模拟发送完成，总数：{total}，成功：{success}，失败：{fail}", "info")
    time.sleep(1)
    return redirect(url_for('email.list_tasks'))

