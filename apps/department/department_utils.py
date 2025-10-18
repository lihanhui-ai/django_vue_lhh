"""
部门工具模块，提供部门层级结构相关的工具函数
"""

from .models import OADepartment


def get_department_tree(department=None):
    """
    获取部门树形结构
    :param department: 指定部门，如果为None则从顶级部门开始
    :return: 部门树形结构列表
    """
    if department is None:
        # 获取所有顶级部门（没有父级的部门）
        departments = OADepartment.objects.filter(parent=None, is_active=True)
    else:
        # 获取指定部门的子部门
        departments = department.children.filter(is_active=True)
    
    tree = []
    for dept in departments:
        dept_dict = {
            'id': dept.id,
            'name': dept.name,
            'code': dept.code,
            'intro': dept.intro,
            'children': get_department_tree(dept)  # 递归获取子部门
        }
        tree.append(dept_dict)
    
    return tree


def get_department_hierarchy(department):
    """
    获取部门的层级路径
    :param department: 部门对象
    :return: 部门层级路径列表，从顶级部门到当前部门
    """
    hierarchy = []
    current = department
    
    # 向上遍历到顶级部门
    while current:
        hierarchy.insert(0, {
            'id': current.id,
            'name': current.name,
            'code': current.code
        })
        current = current.parent
    
    return hierarchy


def get_all_descendants(department):
    """
    获取部门的所有后代部门（子部门、孙部门等）
    :param department: 部门对象
    :return: 所有后代部门的查询集
    """
    descendants = []
    
    def _get_children(dept):
        children = dept.children.all()
        descendants.extend(children)
        for child in children:
            _get_children(child)
    
    _get_children(department)
    return descendants