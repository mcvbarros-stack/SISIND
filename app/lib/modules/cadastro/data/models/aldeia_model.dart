import 'terra_indigena_model.dart';

class AldeiaModel {
  const AldeiaModel({
    required this.id,
    required this.nome,
    required this.municipioId,
    this.codigoFunai,
    this.codigoIbge,
    this.terraIndigenaId,
    this.estadoId,
    this.paisId,
    this.latitude,
    this.longitude,
    this.coordenadaRestrita = true,
    this.contextoTerritorial = 'TERRA_INDIGENA',
    this.dsei,
    this.poloBase,
    this.populacaoEstimada,
    this.acessoInternet,
    this.observacoes,
    this.etnias = const [],
  });

  final String id;
  final String nome;
  final String municipioId;
  final String? codigoFunai;
  final String? codigoIbge;
  final String? terraIndigenaId;
  final String? estadoId;
  final String? paisId;
  final double? latitude;
  final double? longitude;
  final bool coordenadaRestrita;
  final String contextoTerritorial;
  final String? dsei;
  final String? poloBase;
  final int? populacaoEstimada;
  final String? acessoInternet;
  final String? observacoes;
  final List<RefResumoModel> etnias;

  factory AldeiaModel.fromJson(Map<String, dynamic> json) {
    return AldeiaModel(
      id: json['id'] as String,
      nome: json['nome'] as String,
      municipioId: json['municipio_id'] as String,
      codigoFunai: json['codigo_funai'] as String?,
      codigoIbge: json['codigo_ibge'] as String?,
      terraIndigenaId: json['terra_indigena_id'] as String?,
      estadoId: json['estado_id'] as String?,
      paisId: json['pais_id'] as String?,
      latitude: json['latitude'] != null ? double.tryParse(json['latitude'].toString()) : null,
      longitude: json['longitude'] != null ? double.tryParse(json['longitude'].toString()) : null,
      coordenadaRestrita: (json['coordenada_restrita'] as bool?) ?? true,
      contextoTerritorial: (json['contexto_territorial'] as String?) ?? 'TERRA_INDIGENA',
      dsei: json['dsei'] as String?,
      poloBase: json['polo_base'] as String?,
      populacaoEstimada: json['populacao_estimada'] as int?,
      acessoInternet: json['acesso_internet'] as String?,
      observacoes: json['observacoes'] as String?,
      etnias: (json['etnias'] as List<dynamic>? ?? const [])
          .map((e) => RefResumoModel.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
