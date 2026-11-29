class FtestBaseError(Exception):
  """Базовый класс исключений для библиотеки ftest"""
  def __init__(self, message: str):
    super().__init__(message)
    self.message = message

class SignatureParsingError(FtestBaseError):
  """Вызывается если не получилось распарсить сигнатуру"""
  def __init__(self, func_name: str, reason: str):
    self.func_name = func_name
    super().__init__(f'Не удалось получить сигнатуру функции {func_name}')

class FuzzingGenerationError(FtestBaseError):
  """Вызывается если данный тип не поддерживается фаззингом"""
  pass

class MutationError(FtestBaseError):
  """Вызывается при ошибке создания мутанта при мутационном тестировании"""
  pass

