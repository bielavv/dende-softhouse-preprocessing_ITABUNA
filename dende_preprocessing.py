from dende_statistics import Statistics
from typing import Dict, List, Set, Any

class MissingValueProcessor:
    def __init__(self, dataset: Dict[str, List[Any]]):
        self.dataset = dataset

    def _get_target_columns(self, columns: Set[str]) -> List[str]:
        #vocês deveriam validar se as colunas existem no dataset, pois podemos 
        # ter por exemplo um dataset com colunas 'A', 'B', 'C' e o usuário passar columns={'D', 'E'} que não existem
        # esse código abaixo foi entregue, mas não fazia a validação
        return list(columns) if columns else list(self.dataset.keys())

    def isna(self, columns: Set[str] = None) -> Dict[str, List[Any]]:

        #Não foi implementada a validação de colunas, então se o usuário passar colunas que não existem no dataset,
        # o código irá falhar
        target_cols = self._get_target_columns(columns)
        
        # isso poderia ser simplificado:
        # num_rows = len(self.dataset[target_cols[0]])  # assumindo que todas as colunas têm o mesmo número de linhas
        num_rows = len(next(iter(self.dataset.values())))

        # vocês deveriam criar uma função que cria o dataset vazio, pois esse código é repetido em isna e notna
        # def create_empty_subset(self) -> Dict[str, List[Any]]:
        #     return {col: [] for col in self.dataset.keys()}
        subset = {col: [] for col in self.dataset.keys()}
        
        for i in range(num_rows):
            if any(self.dataset[col][i] is None for col in target_cols):
                for col in self.dataset.keys():
                    subset[col].append(self.dataset[col][i])

        return subset

    def notna(self, columns: Set[str] = None) -> Dict[str, List[Any]]:

        # mesma coisa aqui, não tem validação de colunas, então se o usuário passar colunas que não existem no dataset, 
        # o código irá falhar
        target_cols = self._get_target_columns(columns)

        #reutilizar a função de criação de dataset vazio aqui também
        num_rows = len(next(iter(self.dataset.values())))
        subset = {col: [] for col in self.dataset.keys()}

        for i in range(num_rows):
            if all(self.dataset[col][i] is not None for col in target_cols):
                for col in self.dataset.keys():
                    subset[col].append(self.dataset[col][i])

        # uma dica que eu dou é criar uma função que recebe um booleano e retorna o dataset filtrado, 
        # assim vocês evitam repetir código
        return subset

    def fillna(self, columns: Set[str] = None, value: Any = 0) -> Dict[str, List[Any]]:
   
        target_cols = self._get_target_columns(columns)
        
        for col in target_cols:

            # essa validação de coluna deveria ser feita na função _get_target_columns, assim vocês evitam repetir código
            if col not in self.dataset:
                continue
            
            
            dados = self.dataset[col]
            valores_nao_nulos = [x for x in dados if x is not None]

            # poderia ter simplificado aqui 
            if valores_nao_nulos:

                # eu gostei disso, é uma boa prática verificar se os valores são numéricos antes de tentar converter,
                # assim evitamos erros
                # vou dar um bônus por isso

                todos_numericos = all(isinstance(x, (int, float)) for x in valores_nao_nulos)
                
                if todos_numericos:
                    try:
                        valor_preenchimento = float(value)
                    except (ValueError, TypeError):
                        valor_preenchimento = 0.0
                    self.dataset[col] = [
                        float(x) if x is not None else valor_preenchimento
                        for x in dados
                    ]
                else:
                    self.dataset[col] = [
                        value if x is None else x
                        for x in dados
                    ]
            else:
                self.dataset[col] = [
                    value if x is None else x
                    for x in dados
                ]
        
        return self.dataset

    def dropna(self, columns: Set[str] = None) -> Dict[str, List[Any]]:
        # mesma coisa aqui, não tem validação de colunas, então se o usuário passar colunas que não existem no dataset,
        # o código irá falhar
        target_cols = self._get_target_columns(columns)

        #poderia simplificar também considerando que todas as colunas têm o mesmo número de linhas
        # num_rows = len(self.dataset[target_cols[0]])  # assumindo que todas as colunas têm o mesmo número de linhas

        num_rows = len(next(iter(self.dataset.values())))

        # identação errada aqui, isso pode causou problemas
        indices_validos = [i for i in range(num_rows) 
                          if all(self.dataset[col][i] is not None for col in target_cols)]
                          
        for col in self.dataset.keys():
            self.dataset[col] = [self.dataset[col][i] for i in indices_validos]

        # vocês poderiam ter simplificado isso chamando a função notna: 
        # self.dataset = self.notna(columns)

        return self.dataset

class Scaler:
    def __init__(self, dataset: Dict[str, List[Any]], stats_obj: Statistics = None):
        self.dataset = dataset
        self.stats = stats_obj #opa, bom, hein? ai sim, isso é uma boa prática, assim evitamos ter que criar um 
        # novo objeto de estatísticas toda vez que chamamos o escalonamento, e também evitamos ter que passar o dataset
        # para o objeto de estatísticas toda vez que chamamos o escalonamento, isso é eficiente e organizado

    def _get_target_columns(self, columns: Set[str]) -> List[str]:
        # vocês poderia criar uma função utilitária para a validação de colunas, assim evitamos repetir código
        return list(columns) if columns else list(self.dataset.keys())

    def minMax_scaler(self, columns: Set[str] = None) -> Dict[str, List[Any]]:

        # mesma coisa aqui, não tem validação de colunas, então se o usuário passar colunas que não existem no dataset,
        # o código irá falhar
        target_cols = self._get_target_columns(columns)
        for col in target_cols:
            dados = self.dataset[col] # pode produzir, pois col não foi validada

            # boa, simplicidade na escrita
            v_min, v_max = min(dados), max(dados)
            diff = v_max - v_min

            #boa, simplificidade na escrita, e também boa prática aplicada ao verificar se o denominador é zero antes 
            # de tentar dividir, assim evitamos erros
            self.dataset[col] = [(x - v_min) / diff if diff != 0 else 0.0 for x in dados]
            
        return self.dataset

    def standard_scaler(self, columns: Set[str] = None) -> Dict[str, List[Any]]:

        # mesma coisa aqui, não tem validação de colunas, então se o usuário passar colunas que não existem no dataset,
        # o código irá falhar
        target_cols = self._get_target_columns(columns)
        
        for col in target_cols:
            col_stats = Statistics({col: self.dataset[col]}) # oxente, não entendi, o Statistics já tem o dataset, 
            # por que criar um novo objeto de estatísticas só para calcular a média e o desvio padrão de uma coluna?
            
            mu = col_stats.mean(col)
            sigma = col_stats.stdev(col)
            
            # boa, simplicidade na escrita, e também boa prática aplicada ao verificar se o denominador é zero antes de tentar dividir,
            self.dataset[col] = [(x - mu) / sigma if sigma != 0 else 0.0 for x in self.dataset[col]]
            
        return self.dataset

class Encoder:
    def __init__(self, dataset: Dict[str, List[Any]]):
        self.dataset = dataset

    def label_encode(self, columns: Set[str]) -> Dict[str, List[Any]]:
        # mesma coisa aqui, não tem validação de colunas, então se o usuário passar colunas que não existem no dataset,
        # o código irá falhar

        for col in columns:
            
            # poderia validar antes se os dados são do tipo string, assim evitamos erros, e só aplicamos 
            # a codificação para dados não numéricos, pois se os dados já forem numéricos, não faz sentido 
            # aplicar a codificação, isso é uma boa prática

            # poderia ser mais simples: 
            # categorias = sorted(set(self.dataset[col]))

            categorias = sorted(list(set(str(x) for x in self.dataset[col])))

            # boa, simplicidade na escrita
            mapping = {val: i for i, val in enumerate(categorias)} 

            self.dataset[col] = [mapping[str(v)] for v in self.dataset[col]]

        return self.dataset

    def oneHot_encode(self, columns: Set[str]) -> Dict[str, List[Any]]:
        # mesma coisa aqui, não tem validação de colunas, então se o usuário passar colunas que não existem no dataset,
        # o código irá falhar
        for col in list(columns):
            # poderia ser simplificado:
            # categorias = sorted(set(self.dataset[col]))
            categorias = sorted(list(set(self.dataset[col]))) 
            # não precisava remover, vocês poderiam deixar a coluna original e criar as novas colunas de one-hot
            # encoding, isso é uma boa prática, pois assim mantemos a informação original e também temos as colunas codificadas, 
            # isso é útil para análises futuras, mas tá tranquilo também removendo
            original = self.dataset.pop(col)
            for cat in categorias:
                # boa, simplicidade na escrita, e também boa prática aplicada ao criar novas colunas para cada categoria
                self.dataset[f"{col}_{cat}"] = [1 if x == cat else 0 for x in original]
        return self.dataset

class Preprocessing:
    def __init__(self, dataset: Dict[str, List[Any]]):
        self.dataset = dataset
        # vocês poderiam ter reaproveitado o código de validação de colunas aqui, assim evitamos repetir código,
        #  e também garantimos que o dataset está consistente desde o início, isso é uma boa prática
        # poderíamos a validação do Statistics. 
        self._validate_dataset_shape()
        
        self.missing_values = MissingValueProcessor(self.dataset)
        self.scaler = Scaler(self.dataset)
        self.encoder = Encoder(self.dataset)
        
        # isso deveria ter vindo antes
        try:
            self.statistics = Statistics(self.dataset)
            self.scaler.stats = self.statistics
        except:
            self.statistics = None

    def _validate_dataset_shape(self):
        if not self.dataset: return
        lengths = [len(v) for v in self.dataset.values()]
        if len(set(lengths)) > 1:
            raise ValueError("Todas as colunas devem ter o mesmo comprimento.")

    def isna(self, columns: Set[str] = None) -> Dict[str, List[Any]]:
        return self.missing_values.isna(columns)

    def notna(self, columns: Set[str] = None) -> Dict[str, List[Any]]:
        return self.missing_values.notna(columns)

    def fillna(self, columns: Set[str] = None, value: Any = 0) -> Dict[str, List[Any]]:
        self.missing_values.fillna(columns, value)
        self._update_stats_safely()
        return self.dataset

    def dropna(self, columns: Set[str] = None) -> Dict[str, List[Any]]:
        self.missing_values.dropna(columns)
        self._update_stats_safely()
        return self.dataset

    def _update_stats_safely(self):
        try:
            self.statistics = Statistics(self.dataset)
            self.scaler.stats = self.statistics
        except (TypeError, ValueError, KeyError):
            pass

    def scale(self, columns: Set[str] = None, method: str = 'minMax') -> Dict[str, List[Any]]:
        if method == 'minMax':
            return self.scaler.minMax_scaler(columns)
        elif method == 'standard':
            return self.scaler.standard_scaler(columns)
        else:
            raise ValueError(f"Método de escalonamento '{method}' não suportado.")

    def encode(self, columns: Set[str], method: str = 'label') -> Dict[str, List[Any]]:
        if method == 'label':
            return self.encoder.label_encode(columns)
        elif method == 'oneHot':
            return self.encoder.oneHot_encode(columns)
        else:
            raise ValueError(f"Método de codificação '{method}' não suportado.")