import '../../domain/entities/etnia.dart';

class EtniaModel extends Etnia {
  const EtniaModel({
    required super.id,
    required super.nome,
    super.codigoFunai,
    super.codigoIbge,
    super.sequencialIbge,
    super.agrupamentoIbge,
    super.grafiasAlternativas,
    super.troncoLinguistico,
    super.familiaLinguistica,
    super.observacoes,
  });

  factory EtniaModel.fromJson(Map<String, dynamic> json) {
    return EtniaModel(
      id: json['id'] as String,
      nome: json['nome'] as String,
      codigoFunai: json['codigo_funai'] as String?,
      codigoIbge: json['codigo_ibge'] as String?,
      sequencialIbge: json['sequencial_ibge'] as String?,
      agrupamentoIbge: json['agrupamento_ibge'] as String?,
      grafiasAlternativas: (json['grafias_alternativas'] as List<dynamic>? ?? const [])
          .map((e) => e.toString())
          .toList(),
      troncoLinguistico: json['tronco_linguistico'] as String?,
      familiaLinguistica: json['familia_linguistica'] as String?,
      observacoes: json['observacoes'] as String?,
    );
  }
}
