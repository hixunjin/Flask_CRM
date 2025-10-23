from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User  # 假设用户模型在 app.models 中定义
from app import db  # 假设数据库对象在 app.__init__.py 中初始化

# 创建用户蓝图
user_bp = Blueprint('user', __name__)


#登录功能
# 登录功能
@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    用户登录视图：
    - 检查用户名和密码
    - 登录后根据身份显示不同欢迎信息
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # 从数据库中查找用户
        user = User.query.filter_by(username=username).first()

        # 验证用户名和密码
        if user and user.check_password(password):
            # 使用 Flask-Login 登录用户
            login_user(user)

            # 根据身份显示不同欢迎信息
            if user.is_admin:
                msg = f"欢迎您，管理员:{user.username}"
            else:
                msg = f"欢迎您，用户:{user.username}"

            #return render_template('index.html',user=user,welcome_msg=msg)
            return redirect(url_for('user.user_index'))
        # 用户名或密码错误
        error = "用户名或密码错误"
        return render_template('login.html', error=error)

    # GET 请求渲染登录页面
    return render_template('login.html')


# -------------------- 登出逻辑 --------------------
@user_bp.route('/logout')
@login_required
def logout():
    """
    用户登出功能：
    - 需要登录状态
    - 清除登录信息并返回登录页
    """
    logout_user()
    flash('已登出', 'info')
    return redirect(url_for('user.login'))


# -------------------- 修改密码 --------------------
@user_bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """
    用户修改密码功能：
    - 校验当前密码
    - 检查两次新密码是否一致
    - 更新数据库中的密码哈希
    """
    if request.method == 'POST':
        # 获取表单字段
        current_pwd = request.form.get('current_password')
        new_pwd = request.form.get('new_password')
        confirm_pwd = request.form.get('confirm_password')

        # 验证当前密码是否正确
        if not current_user.check_password(current_pwd):
            flash('当前密码错误', 'danger')
            return render_template('change_password.html')

        # 检查新密码两次输入是否一致
        if new_pwd != confirm_pwd:
            flash('两次输入的密码不一致', 'danger')
            return render_template('change_password.html')

        # 更新密码
        current_user.set_password(new_pwd)
        db.session.commit()

        flash('密码修改成功', 'success')
        return redirect(url_for('user.user_index'))

    # GET 请求显示修改密码页面
    return render_template('change_password.html')


# -------------------- 管理员创建用户 --------------------
@user_bp.route('/admin/create_user', methods=['GET', 'POST'])
@login_required
def admin_create_user():
    """
    管理员创建/修改其他用户：
    - 仅管理员可访问
    - 检查用户名和邮箱唯一性
    - 添加新用户到数据库
    """
    # 权限验证：必须是管理员
    if not current_user.is_admin:
        flash('无权限', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        # 获取表单数据
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        is_admin = bool(request.form.get('is_admin'))

        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            return render_template('admin_create_user.html')

        # 检查邮箱是否已使用
        if email and User.query.filter_by(email=email).first():
            flash('邮箱已被使用', 'danger')
            return render_template('admin_create_user.html')

        # 创建新用户
        user = User(username=username, email=email, is_admin=is_admin)
        user.set_password(password)

        # 保存到数据库
        db.session.add(user)
        db.session.commit()

        flash('用户创建成功', 'success')
        return redirect(url_for('user.user_index'))

    # GET 请求显示用户创建表单
    return render_template('admin_create_user.html')


#缺少一个首页函数


@user_bp.route('/index',methods=["GET"])
@login_required
def user_index():
    if current_user.is_admin:
        msg = f"欢迎您，管理员:{current_user.username}"
    else:
        msg = f"欢迎您，用户:{current_user.username}"


    print(msg)


    return render_template('index.html',user=current_user,msg=msg)