from flask import Blueprint,render_template,request,redirect,url_for,flash
from app.extensions import db
from flask_login import login_required
from app.models.email_log import EmailBlacklist


"""
这个url_for的参数形式:蓝图名称.视图函数的名字
return render_template(url_for('blacklist.list_blacklist'))


"""

#创建蓝图对象

blacklist_bp = Blueprint('blacklist',__name__,url_prefix='/blacklist')


#黑名单列表展示(具有基本分页功能)
@blacklist_bp.route('/',methods=['GET'])
@login_required
def list_blacklist():
    page = request.args.get('page',1,type=int)
    pagination = EmailBlacklist.query.order_by(EmailBlacklist.created_at.desc()).paginate(page=page, per_page=10)
    blacklists = pagination.items
    return render_template('blacklist_list.html', blacklists=blacklists, pagination=pagination)




#添加黑名单
@blacklist_bp.route('/add',methods=['POST'])
@login_required

def add_blacklist():
    #获取表单数据
    email = request.form.get('email')
    reason = request.form.get('reason','')  #允许为空


    #邮箱不允许为空
    if not email:
        flash("邮箱不能为空",'warning')
        return redirect(url_for('blacklist.list_blacklist'))



    #检查要加入的邮箱是否已经存在于黑名单中
    exists = EmailBlacklist.query.filter_by(email=email).first()
    if exists:
        flash('改邮箱已经存在与黑名单中')
        return redirect(url_for('blacklist.list_blacklist'))



    #整理数据，添加到数据库中
    new_item = EmailBlacklist(email=email,reason=reason)
    db.session.add(new_item)
    db.session.commit()

    flash("邮箱已经添加到黑名单中",'success')
    return redirect(url_for('blacklist.list_blacklist'))


#删除黑名单邮箱(在Flask中，删除数据使用的是POST请求)
@blacklist_bp.route('/delete/<int:id>',methods=['POST'])
@login_required

def delete_blacklist(id):

    #先获取到要删除的邮箱
    item = EmailBlacklist.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()

    flash("黑名单已经删除",'success')
    return redirect(url_for('blacklist.list_blacklist'))







