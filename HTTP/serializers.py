import json

class Serializers:
    def databaseinfo_to_json(result, return_array=False):
        tuples_list = result.fetchall()
        dicts_list = []
        dict_keys = ("id", "code", "name", "sign")
        for tuple in tuples_list:
            current_dict = {}
            for i in range(len(tuple)):
                current_dict[dict_keys[i]] = tuple[i]
            dicts_list.append(current_dict)
        if return_array:
            json_data = json.dumps(dicts_list, ensure_ascii=False)
        else:
            json_data = json.dumps(dicts_list[0], ensure_ascii=False) if dicts_list else None
        return json_data
    def currencies_urlinfo_to_json(parsed_data):
        dict_to_insert = {}
        dict_keys = ("code", "name", "sign")
        for key_name in dict_keys:
            for key, value in parsed_data.items():
                if key_name == key:
                    dict_to_insert[key_name] = value[0]
        return dict_to_insert
    def exchangerates_urlinfo_to_json(parsed_data):
        dict_to_insert = {}
        dict_keys = ("baseCurrencyCode", "targetCurrencyCode", "rate")
        for key_name in dict_keys:
            for key, value in parsed_data.items():
                if key_name == key:
                    dict_to_insert[key_name] = value[0]
        return dict_to_insert