from task import send_monthly_report

send_monthly_report.delay()
print("Monthly report task triggered!")
