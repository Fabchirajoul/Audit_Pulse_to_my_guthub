
from db_utils import get_db_connection
import os
from werkzeug.utils import secure_filename
from datetime import datetime
from flask import Flask, request

def fetch_sub_folder_documents():
    sub_folders = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT [id], [sub_folder_name]
            FROM [AuditPlanningDatabase].[dbo].[Planning_Documents]
            ORDER BY [id] ASC
        """)
        rows = cursor.fetchall()
        sub_folders = [{'id': row[0], 'sub_folder_name': row[1]} for row in rows]

    except Exception as e:
        print(f"Error fetching sub folders: {e}")
    finally:
        if conn:
            conn.close()

    return sub_folders

def fetch_templates_by_sub_folder_name(sub_folder_name):
    templates = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT [sub_folder_template]
            FROM [AuditPlanningDatabase].[dbo].[Planning_Documents_SUb_folder_items]
            WHERE [sub_folder_name] = ?
            ORDER BY [sub_folder_template] ASC
        """, (sub_folder_name,))
        rows = cursor.fetchall()
        templates = [row[0] for row in rows]
    except Exception as e:
        print(f"Error fetching sub folder templates: {e}")
    finally:
        if conn:
            conn.close()

    return templates


ALLOWED_EXTENSIONS = {'pdf', 'xls', 'xlsx', 'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def insert_planning_document(file, uploaded_by, sub_folder_name, sub_folder_template, document_title, upload_folder=None):
    if not (file and allowed_file(file.filename)):
        return "invalid_file"

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        file_content = file.read()
        original_filename = secure_filename(file.filename)

        cursor.execute("""
            INSERT INTO [AuditPlanningDatabase].[dbo].[Planning_Documents_SUb_folder_items]
            ([created_at], [uploaded_by], [sub_folder_name], [sub_folder_template], [Document_title], [sub_folder_template_document_upload], [original_filename])
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now(),
            uploaded_by,
            sub_folder_name,
            sub_folder_template,
            document_title,
            file_content,
            original_filename
        ))

        conn.commit()
        return "success"

    except Exception as e:
        print(f"Error inserting planning document: {e}")
        return "error"

    finally:
        if conn:
            conn.close()

def fetch_sub_folder_document_counts():
    results = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                [sub_folder_name], 
                COUNT([Document_title]) AS document_count
            FROM [AuditPlanningDatabase].[dbo].[Planning_Documents_SUb_folder_items]
            GROUP BY [sub_folder_name]
            ORDER BY [sub_folder_name] ASC
        """)
        rows = cursor.fetchall()
        results = [{'sub_folder_name': row[0], 'document_count': row[1]} for row in rows]

    except Exception as e:
        print(f"Error fetching document counts: {e}")
    finally:
        if conn:
            conn.close()

    return results



from math import ceil

def fetch_uploaded_documents_grouped_by_folder_and_template_paginated(per_page=5):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                pd.id,
                pd.created_at,
                reg.FullNames AS uploaded_by,
                pd.sub_folder_name,
                pd.sub_folder_template,
                pd.Document_title,
                pd.original_filename
            FROM [AuditPlanningDatabase].[dbo].[Planning_Documents_SUb_folder_items] AS pd
            JOIN [AuditPlanningDatabase].[dbo].[Audit_Planning_Register] AS reg
                ON pd.uploaded_by = reg.email
            WHERE 
                pd.Document_title IS NOT NULL
                AND pd.sub_folder_template_document_upload IS NOT NULL
            ORDER BY pd.sub_folder_name ASC, pd.sub_folder_template ASC, pd.created_at DESC
        """)

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        all_docs = [dict(zip(columns, row)) for row in rows]

        grouped = {}
        for doc in all_docs:
            folder = doc['sub_folder_name']
            template = doc['sub_folder_template']

            if folder not in grouped:
                grouped[folder] = {}

            if template not in grouped[folder]:
                grouped[folder][template] = []

            grouped[folder][template].append(doc)

        # Now paginate each list in the structure
        result = {}
        for folder, templates in grouped.items():
            result[folder] = {}
            for template, docs in templates.items():
                # Get page from query param like ?page_Minutes_and_Reports_Committee_Minutes=2
                safe_key = f"{folder}_{template}".replace(" ", "_").replace("-", "_")
                page_param = f"page_{safe_key}"
                current_page = int(request.args.get(page_param, 1))
                total_pages = ceil(len(docs) / per_page)
                start = (current_page - 1) * per_page
                end = start + per_page
                result[folder][template] = {
                    "documents": docs[start:end],
                    "current_page": current_page,
                    "total_pages": total_pages,
                    "page_param": page_param
                }

        return result

    except Exception as e:
        print(f"Error: {e}")
        return {}

    finally:
        if conn:
            conn.close()



