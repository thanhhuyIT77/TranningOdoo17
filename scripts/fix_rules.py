# -*- coding: utf-8 -*-
"""
Script để fix record rules cho project_study
Chạy script này trong Odoo shell để xóa và tạo lại rules
"""

def fix_project_study_rules(env):
    """Xóa và tạo lại record rules cho project_study"""
    
    # Tìm model
    model = env['ir.model'].search([('model', '=', 'project.study')])
    if not model:
        print("Model project.study không tồn tại!")
        return
    
    # Xóa các rules cũ
    old_rules = env['ir.rule'].search([
        ('model_id', '=', model.id),
        ('name', 'like', 'Project Study%')
    ])
    if old_rules:
        print(f"Đang xóa {len(old_rules)} rules cũ...")
        old_rules.unlink()
        print("Đã xóa rules cũ!")
    
    # Tìm groups
    user_group = env.ref('project_study.group_project_study_user', raise_if_not_found=False)
    manager_group = env.ref('project_study.group_project_study_manager', raise_if_not_found=False)
    
    if not user_group:
        print("Không tìm thấy group_project_study_user!")
        return
    
    if not manager_group:
        print("Không tìm thấy group_project_study_manager!")
        return
    
    # Tạo lại rule cho Manager
    manager_rule = env['ir.rule'].create({
        'name': 'Project Study: Manager sees all',
        'model_id': model.id,
        'domain_force': '[(1, "=", 1)]',
        'global': True,
        'groups': [(6, 0, [manager_group.id])],
        'active': True,
    })
    print(f"Đã tạo rule Manager: {manager_rule.id}")
    
    # Tạo lại rule cho User
    user_rule = env['ir.rule'].create({
        'name': 'Project Study: User sees own or assigned',
        'model_id': model.id,
        'domain_force': "['|', ('create_uid', '=', user.id), ('user_id', '=', user.id)]",
        'global': True,
        'groups': [(6, 0, [user_group.id])],
        'active': True,
    })
    print(f"Đã tạo rule User: {user_rule.id}")
    
    # Tạo rule multi-company nếu cần
    company_rule = env['ir.rule'].search([
        ('model_id', '=', model.id),
        ('name', '=', 'Project Study: multi-company')
    ])
    if not company_rule:
        env['ir.rule'].create({
            'name': 'Project Study: multi-company',
            'model_id': model.id,
            'domain_force': "[('company_id', 'in', company_ids + [False])]",
            'global': True,
            'active': True,
        })
        print("Đã tạo rule multi-company")
    
    print("\nHoàn thành! Vui lòng refresh trình duyệt và test lại.")
    return True

# Để chạy script này, mở Odoo shell và chạy:
# python odoo-bin shell -c odoo.conf -d odoo-user
# Sau đó trong shell:
# >>> from addons.project_study.scripts.fix_rules import fix_project_study_rules
# >>> fix_project_study_rules(env)
