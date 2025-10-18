def get_responder(request):
    """
    获取审批人
    规则:
    1. 如果是超级用户，审批人是自己
    2. 如果部门有领导，则使用部门领导
    3. 否则使用超级用户作为审批人
    """
    user = request.user
    
    # 如果是超级用户，审批人是自己
    if user.is_superuser:
        return user
    
    # 如果用户所在部门有领导，则使用部门领导
    if user.department and user.department.leader:
        return user.department.leader
    
    # 否则查找一个超级用户作为审批人
    from apps.department.models import OAUser
    responder = OAUser.objects.filter(is_superuser=True).first()
    return responder