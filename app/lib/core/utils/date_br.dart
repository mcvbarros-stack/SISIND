/// Utilitários para datas no padrão brasileiro (`DD/MM/AAAA`) e conversão para ISO (`AAAA-MM-DD`).
class DateBr {
  DateBr._();

  static String formatar(DateTime dt) {
    final dd = dt.day.toString().padLeft(2, '0');
    final mm = dt.month.toString().padLeft(2, '0');
    return '$dd/$mm/${dt.year}';
  }

  /// Converte ISO (`AAAA-MM-DD`) ou `DD/MM/AAAA` para exibição `DD/MM/AAAA`.
  static String isoParaBr(String? valor) {
    if (valor == null || valor.trim().isEmpty) return '';
    final texto = valor.trim();
    final partesIso = texto.split('-');
    if (partesIso.length == 3 && partesIso[0].length == 4) {
      final dia = partesIso[2].split('T').first.padLeft(2, '0');
      final mes = partesIso[1].padLeft(2, '0');
      return '$dia/$mes/${partesIso[0]}';
    }
    return texto;
  }

  /// Faz parse de `DD/MM/AAAA` ou `AAAA-MM-DD` para `DateTime`.
  static DateTime? parse(String? valor) {
    if (valor == null || valor.trim().isEmpty) return null;
    final texto = valor.trim();
    if (texto.contains('/')) {
      final partes = texto.split('/');
      if (partes.length != 3) return null;
      final dia = int.tryParse(partes[0]);
      final mes = int.tryParse(partes[1]);
      final ano = int.tryParse(partes[2]);
      if (dia == null || mes == null || ano == null || ano < 1900 || ano > 2100) {
        return null;
      }
      final dt = DateTime(ano, mes, dia);
      if (dt.year != ano || dt.month != mes || dt.day != dia) return null;
      return dt;
    }
    return DateTime.tryParse(texto);
  }

  /// Converte `DD/MM/AAAA` (ou `AAAA-MM-DD`) para ISO `AAAA-MM-DD` aceito pela API.
  static String? brParaIso(String? valor) {
    if (valor == null || valor.trim().isEmpty) return null;
    final dt = parse(valor);
    if (dt == null) return null;
    final mm = dt.month.toString().padLeft(2, '0');
    final dd = dt.day.toString().padLeft(2, '0');
    return '${dt.year}-$mm-$dd';
  }

  /// Validador pronto para `TextFormField` (aceita vazio quando `obrigatoria == false`).
  static String? validar(String? valor, {bool obrigatoria = false}) {
    final texto = valor?.trim() ?? '';
    if (texto.isEmpty) {
      return obrigatoria ? 'Informe a data (DD/MM/AAAA)' : null;
    }
    if (parse(texto) == null) {
      return 'Data inválida. Use DD/MM/AAAA';
    }
    return null;
  }
}
