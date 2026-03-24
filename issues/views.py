import json
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Reporter, Issue, CriticalIssue, LowPriorityIssue


def read_json(file_path):
    if not os.path.exists(file_path):
        return []

    with open(file_path, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def write_json(file_path, data):
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)


@csrf_exempt
def reporters(request):
    file_path = "reporters.json"

    if request.method == "POST":
        try:
            data = json.loads(request.body)

            reporter = Reporter(**data)
            reporter.validate()

            data_list = read_json(file_path)
            data_list.append(reporter.to_dict())

            write_json(file_path, data_list)

            return JsonResponse(reporter.to_dict(), status=201)

        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=400)

        except Exception:
            return JsonResponse({"error": "Invalid request body"}, status=400)

    data_list = read_json(file_path)

    reporter_id = request.GET.get("id")

    if reporter_id:
        try:
            reporter_id = int(reporter_id)
        except ValueError:
            return JsonResponse({"error": "Invalid ID"}, status=400)

        for item in data_list:
            if item["id"] == reporter_id:
                return JsonResponse(item, status=200)

        return JsonResponse({"error": "Reporter not found"}, status=404)

    return JsonResponse(data_list, safe=False)


@csrf_exempt
def issues(request):
    file_path = "issues.json"

    if request.method == "POST":
        try:
            data = json.loads(request.body)

            if data.get("priority") == "critical":
                issue = CriticalIssue(**data)
            elif data.get("priority") == "low":
                issue = LowPriorityIssue(**data)
            else:
                issue = Issue(**data)

            issue.validate()

            data_list = read_json(file_path)
            data_list.append(issue.to_dict())

            write_json(file_path, data_list)

            response = issue.to_dict()
            response["message"] = issue.describe()

            return JsonResponse(response, status=201)

        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=400)

        except Exception:
            return JsonResponse({"error": "Invalid request body"}, status=400)

    data_list = read_json(file_path)

    issue_id = request.GET.get("id")
    status_filter = request.GET.get("status")

    if issue_id:
        try:
            issue_id = int(issue_id)
        except ValueError:
            return JsonResponse({"error": "Invalid ID"}, status=400)

        for item in data_list:
            if item["id"] == issue_id:
                return JsonResponse(item, status=200)

        return JsonResponse({"error": "Issue not found"}, status=404)

    if status_filter:
        data_list = [i for i in data_list if i["status"] == status_filter]

    return JsonResponse(data_list, safe=False)