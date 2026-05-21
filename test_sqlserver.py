from sqlserver import check_appointment

# Test avec une matricule fictive
result = check_appointment("TEST 123")
print(f"Résultat: {result}")