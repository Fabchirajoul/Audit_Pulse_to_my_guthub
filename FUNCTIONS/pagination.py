
from math import ceil

def paginate_processes(processes, page, per_page=6):
    total = len(processes)
    total_pages = ceil(total / per_page)
    start = (page - 1) * per_page
    end = start + per_page
    paginated = processes[start:end]
    return paginated, total_pages, page