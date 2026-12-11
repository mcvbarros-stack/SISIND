class RefResumoModel {
  const RefResumoModel({required this.id, required this.nome});

  final String id;
  final String nome;

  factory RefResumoModel.fromJson(Map<String, dynamic> json) {
    return RefResumoModel(
      id: json['id'] as String,
      nome: json['nome'] as String,
    );
  }
}

class TerraIndigenaModel {
  const TerraIndigenaModel({
    required this.id,
    required this.nome,
    this.codigoFunai,
    this.codigoIbge,
    this.paisId,
    this.situacaoFundiaria,
    this.modalidade,
    this.areaHa,
    this.crFunai,
    this.observacoes,
    this.estados = const [],
    this.municipios = const [],
    this.etnias = const [],
  });

  final String id;
  final String nome;
  final String? codigoFunai;
  final String? codigoIbge;
  final String? paisId;
  final String? situacaoFundiaria;
  final String? modalidade;
  final double? areaHa;
  final String? crFunai;
  final String? observacoes;
  final List<RefResumoModel> estados;
  final List<RefResumoModel> municipios;
  final List<RefResumoModel> etnias;

  factory TerraIndigenaModel.fromJson(Map<String, dynamic> json) {
    return TerraIndigenaModel(
      id: json['id'] as String,
      nome: json['nome'] as String,
      codigoFunai: json['codigo_funai'] as String?,
      codigoIbge: json['codigo_ibge'] as String?,
      paisId: json['pais_id'] as String?,
      situacaoFundiaria: json['situacao_fundiaria'] as String?,
      modalidade: json['modalidade'] as String?,
      areaHa: json['area_ha'] != null ? double.tryParse(json['area_ha'].toString()) : null,
      crFunai: json['cr_funai'] as String?,
      observacoes: json['observacoes'] as String?,
      estados: (json['estados'] as List<dynamic>? ?? const [])
          .map((e) => RefResumoModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      municipios: (json['municipios'] as List<dynamic>? ?? const [])
          .map((e) => RefResumoModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      etnias: (json['etnias'] as List<dynamic>? ?? const [])
          .map((e) => RefResumoModel.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
