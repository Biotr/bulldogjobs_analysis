import pandas as pd


class Converter:
    @staticmethod
    def get_avg_salary_by_experience(dataframe):
        exp_levels = dataframe["doswiadczenie"].unique()
        results = []

        for level in exp_levels:
            subset = dataframe[dataframe["doswiadczenie"] == level]
            total_sum = subset["srednia"].sum()
            count = len(subset)
            average = total_sum / count

            results.append({"doswiadczenie": level, "srednia_PLN": round(average, 2), "liczba_ofert": count})

        return pd.DataFrame(results).sort_values("srednia_PLN")

    @staticmethod
    def check_remote(loc_list):
        if "Remote" in loc_list:
            return "Zdalna"
        return "Biuro / Hybryda"
