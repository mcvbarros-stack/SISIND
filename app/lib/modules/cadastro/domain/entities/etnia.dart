/// Entidade de domínio Etnia (camada `domain` independente da API).
class Etnia {
  const Etnia({
    required this.id,
    required this.nome,
    this.codigoFunai,
    this.codigoIbge,
    this.sequencialIbge,
    this.agrupamentoIbge,
    this.grafiasAlternativas = const [],
    this.troncoLinguistico,
    this.familiaLinguistica,
    this.observacoes,
  });

  final String id;
  final String nome;
  final String? codigoFunai;
  final String? codigoIbge;
  final String? sequencialIbge;
  final String? agrupamentoIbge;
  final List<String> grafiasAlternativas;
  final String? troncoLinguistico;
  final String? familiaLinguistica;
  final String? observacoes;
}
