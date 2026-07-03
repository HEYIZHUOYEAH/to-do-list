from pathlib import Path
import json
import tkinter as tk
from tkinter import messagebox


# ======================
# 数据保存部分
# ======================

DATA_FILE = Path("tasks.json")


def load_tasks():
    """
    从 tasks.json 读取任务。
    如果文件不存在，就返回空列表。
    """
    if not DATA_FILE.exists():
        return []

    try:
        text = DATA_FILE.read_text(encoding="utf-8")
        return json.loads(text)
    except json.JSONDecodeError:
        messagebox.showwarning("警告", "任务文件损坏，已创建空任务列表。")
        return []


def save_tasks(tasks):
    """
    保存任务到 tasks.json。
    """
    text = json.dumps(tasks, ensure_ascii=False, indent=2)
    DATA_FILE.write_text(text, encoding="utf-8")


def get_next_id(tasks):
    """
    生成下一个任务 id。
    """
    if not tasks:
        return 1

    max_id = max(task["id"] for task in tasks)
    return max_id + 1


# ======================
# 核心功能部分
# ======================

def add_task_by_title(tasks, title, content):
    """
    根据任务内容添加任务。
    """
    title = title.strip()

    content = content.strip()

    if title == "":
        return False

    if content == "":
        return False


    new_task = {
        "id": get_next_id(tasks),
        "title": title,
        "content":content,
        "done": False
    }

    tasks.append(new_task)
    save_tasks(tasks)
    return True

def search_task_by_content(tasks, key_word):

    count_id={}

    key_word = str(key_word).strip().lower()

    for task in tasks:

        task_id = task['id']

        title = str(task["title"]).lower()

        content = str(task["content"]).lower()

        if key_word in title or key_word in content:

            count_id[task_id] = key_word


    return count_id


def delete_task_by_id(tasks, task_id):
    """
    根据 id 删除任务。
    """
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            save_tasks(tasks)
            return True

    return False


def upd_task_by_id(tasks, task_id, title=None, content=None):
    """
        根据 id 更新任务。
    """

    if title =="":
        title =None

    if content =="":
        content = None

    for task in tasks:
        if task['id'] == task_id:

            if title:
                task['title'] = title
            if content:
                task['content'] = content

            save_tasks(tasks)

            return True


    return False



def toggle_task_by_id(tasks, task_id):
    """
    根据 id 切换任务完成状态。
    """
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = not task["done"]
            save_tasks(tasks)
            return True

    return False


# ======================
# 图形界面部分
# ======================

def start_gui():
    tasks = load_tasks()

    display_task = tasks.copy()

    root = tk.Tk()
    root.title("任务清单软件")
    root.geometry("650x900")

    # 标题
    title_label = tk.Label(root, text="任务清单软件", font=("Arial", 18))
    title_label.pack(pady=10)

    # 输入框
    tk.Label(root, text="搜索", font=("Arial", 10)).pack()
    search_entry = tk.Entry(root, width=35, font=("Arial", 12))
    search_entry.pack(pady=5)

    tk.Label(root, text="任务标题", font=("Arial", 10)).pack()
    task_entry_title = tk.Entry(root, width=35, font=("Arial", 12))
    task_entry_title.pack(pady=5)

    tk.Label(root, text="任务内容", font=("Arial", 10)).pack()
    task_text_content = tk.Text(root, width=35, height=4, font=("Arial", 12))
    task_text_content.pack(pady=5)

    # 任务列表
    task_listbox = tk.Listbox(root, width=45, height=15, font=("Arial", 12))
    task_listbox.pack(pady=10)



    def refresh_list(task_source = None):
        """
        刷新界面上的任务列表。
        """

        nonlocal display_task

        if task_source is None:
            display_task = tasks.copy()

        else:
            
            display_task = task_source.copy()

        task_listbox.delete(0, tk.END)

        for task in display_task:
            status = "✅" if task["done"] else "⬜"
            task_listbox.insert(
                tk.END,
                f'{task["id"]}. {status} {task["title"]}'
            )


    def get_selected_task_id():

        """
        获取当前选中的任务 id。
        """


        selected = task_listbox.curselection()

        if not selected:
            messagebox.showwarning("提示", "请先选择一个任务。")
            return None

        index = selected[0]
        task = display_task[index]
        return task["id"]



        

    def upd_task_gui():

        task_id = get_selected_task_id()

        if task_id is None:
            messagebox.showwarning("提示", "应该先选定任务。")
            return

        title = task_entry_title.get()

        content = task_text_content.get("1.0", tk.END).strip()


        if title =="" and content =="":

            messagebox.showwarning("提示", "请在选定任务后先在顶部输入框输入需要修改的内容。")

            return None

        success = upd_task_by_id(tasks, task_id, title, content)

        if success:
            task_entry_title.delete(0, tk.END)
            task_text_content.delete('1.0', tk.END)
            refresh_list()
        else:
            messagebox.showwarning("提示", "恭喜触发彩蛋，找到了未知错误。")



    def search_task_gui():

        key_word = search_entry.get().strip()

        if key_word =="":
            messagebox.showwarning("提示", "请输入文本。")

            return


        search_fdb = search_task_by_content(tasks,key_word)

        if search_fdb:

            count = 0
            task_listbox.delete(0, tk.END)

            new_task_list = []

            for task in tasks:
                if task['id'] in search_fdb:
                    new_task_list.append(task)
                    count +=1

            refresh_list(new_task_list)
            messagebox.showwarning("提示", f"找到{count}个任务")
            search_entry.delete(0, tk.END)


        else:
            messagebox.showwarning("提示", "没有搜索到该任务。")
        return



    def show_all_gui():

        search_entry.delete(0, tk.END)
        refresh_list(tasks)





    def add_task_gui():
        """
        点击添加按钮后执行。
        """
        title = task_entry_title.get()

        content = task_text_content.get("1.0", tk.END).strip()

        success = add_task_by_title(tasks, title, content)


        if success:
            task_entry_title.delete(0, tk.END)
            task_text_content.delete('1.0', tk.END)
            refresh_list()
        else:
            messagebox.showwarning("提示", "任务标题和任务内容都不能为空。")

    def delete_task_gui():
        """
        点击删除按钮后执行。
        """
        task_id = get_selected_task_id()

        if task_id is None:

            return

        confirm = messagebox.askyesno("确定删除","你确定删除任务吗")

        if confirm is False:
            return

        success = delete_task_by_id(tasks, task_id)

        if success:
            refresh_list()
            messagebox.showinfo("成功", "任务已删除。")
        else:
            messagebox.showerror("错误", "没有找到这个任务。")

    def toggle_task_gui():
        """
        点击完成/取消完成按钮后执行。
        """
        task_id = get_selected_task_id()

        if task_id is None:
            return

        success = toggle_task_by_id(tasks, task_id)

        if success:
            refresh_list()
        else:
            messagebox.showerror("错误", "没有找到这个任务。")

    def show_detail_gui():
        """
        查看任务详情。
        """
        selected = task_listbox.curselection()

        if not selected:
            messagebox.showwarning("提示", "请先选择一个任务。")
            return

        index = selected[0]
        task = display_task[index]

        done_text = "已完成" if task["done"] else "未完成"

        messagebox.showinfo(
            "任务详情",
            f"ID: {task['id']}\n"
            f"标题：{task['title']}\n"
            f"内容: {task.get('content', '')}\n"
            f"状态: {done_text}"
        )

    # 按钮区域
    add_button = tk.Button(root, text="添加任务", width=20, command=add_task_gui)
    add_button.pack(pady=2)

    toggle_button = tk.Button(root, text="完成 / 取消完成", width=20, command=toggle_task_gui)
    toggle_button.pack(pady=2)

    delete_button = tk.Button(root, text="删除任务", width=20, command=delete_task_gui)
    delete_button.pack(pady=2)

    upd_button = tk.Button(root, text="更新任务", width=20, command=upd_task_gui)
    upd_button.pack(pady=2)

    upd_button = tk.Button(root, text="搜索任务", width=20, command=search_task_gui)
    upd_button.pack(pady=2)

    upd_button = tk.Button(root, text="显示全部", width=20, command=show_all_gui)
    upd_button.pack(pady=2)

    detail_button = tk.Button(root, text="查看详情", width=20, command=show_detail_gui)
    detail_button.pack(pady=2)



    # 启动时先显示已有任务
    refresh_list()

    root.mainloop()


if __name__ == "__main__":
    start_gui()