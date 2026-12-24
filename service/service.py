from dao.getdao import DAO
import errors.errors as Errors

class Service:

    @staticmethod
    def do_exchange(RequestDTO):
        if all(word in RequestDTO.query for word in ("from", "to", "amount")):
            base_currency = RequestDTO.query[RequestDTO.query.index("from=") + 5: RequestDTO.query.index("&to=")]
            target_currency = RequestDTO.query[RequestDTO.query.index("&to=") + 4: RequestDTO.query.index("&amount=")]
            amount = float(RequestDTO.query[RequestDTO.query.index("&amount=") + 8:])
            data_from_DB = DAO.do_dao_get_two_exchangerates(base_currency, target_currency)
            if data_from_DB:
                rate = float(data_from_DB)
                convertedamount = rate * amount
                print(convertedamount)
                data_to_response =  DAO.do_exchange_response(amount, convertedamount, base_currency, target_currency)
                return data_to_response
            else:
                data_from_DB = DAO.do_dao_get_reverse_exchangerate(base_currency, target_currency)
                if data_from_DB:
                    rate = 1 / float(data_from_DB)
                    convertedamount = rate * amount
                    print(convertedamount)
                    data_to_response = DAO.do_reverse_exchange_response(rate, amount, convertedamount, target_currency, base_currency)
                    return data_to_response
                else:
                    base_rate, target_rate = DAO.do_dao_get_cross_exchangerate(base_currency, target_currency)
                    if base_rate and target_rate:
                        rate = float(target_rate) / float(base_rate)
                        convertedamount = rate * amount
                        print(rate, convertedamount, base_currency, target_currency)
                        data_to_response =  DAO.do_exchange_cross_response(rate, amount, convertedamount, base_currency, target_currency)
                        return data_to_response
                    else:
                        raise Errors.DaoRespondError
