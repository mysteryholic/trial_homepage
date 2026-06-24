from wagtail import hooks


@hooks.register("construct_main_menu")
def hide_explorer_for_operations(request, menu_items):
    if request.user.is_superuser or not request.user.groups.filter(name="operations").exists():
        return
    menu_items[:] = [item for item in menu_items if item.name != "explorer"]

