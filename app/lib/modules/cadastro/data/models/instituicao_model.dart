import 'terra_indigena_model.dart';

class InstituicaoModel {
  const InstituicaoModel({
    required this.id,
    required this.tipo,
    required this.nome,
    this.cnpj,
    this.codigoInep,
    this.codigoCnes,
    this.endereco,
    this.telefone,
    this.email,
    this.responsavel,
    this.latitude,
    this.longitude,
    this.coordenadaRestrita = false,
    this.municipioId,
    this.estadoId,
    this.paisId,
    this.aldeiaId,
    this.terraIndigenaId,
    this.municipio,
    this.estado,
    this.pais,
    this.aldeia,
    this.terraIndigena,
    this.observacoes,
  });

  final String id;
  final String tipo;
  final String nome;
  final String? cnpj;
  final String? codigoInep;
  final String? codigoCnes;
  final String? endereco;
  final String? telefone;
  final String? email;
  final String? responsavel;
  final double? latitude;
  final double? longitude;
  final bool coordenadaRestrita;
  final String? municipioId;
  final String? estadoId;
  final String? paisId;
  final String? aldeiaId;
  final String? terraIndigenaId;
  final RefResumoModel? municipio;
  final RefResumoModel? estado;
  final RefResumoModel? pais;
  final RefResumoModel? aldeia;
  final RefResumoModel? terraIndigena;
  final String? observacoes;

  factory InstituicaoModel.fromJson(Map<String, dynamic> json) {
    return InstituicaoModel(
      id: json['id'] as String,
      tipo: json['tipo'] as String,
      nome: json['nome'] as String,
      cnpj: json['cnpj'] as String?,
      codigoInep: json['codigo_inep'] as String?,
      codigoCnes: json['codigo_cnes'] as String?,
      endereco: json['endereco'] as String?,
      telefone: json['telefone'] as String?,
      email: json['email'] as String?,
      responsavel: json['responsavel'] as String?,
      latitude: json['latitude'] != null
          ? double.tryParse(json['latitude'].toString())
          : null,
      longitude: json['longitude'] != null
          ? double.tryParse(json['longitude'].toString())
          : null,
      coordenadaRestrita: (json['coordenada_restrita'] as bool?) ?? false,
      municipioId: json['municipio_id'] as String?,
      estadoId: json['estado_id'] as String?,
      paisId: json['pais_id'] as String?,
      aldeiaId: json['aldeia_id'] as String?,
      terraIndigenaId: json['terra_indigena_id'] as String?,
      municipio: json['municipio'] != null
          ? RefResumoModel.fromJson(json['municipio'] as Map<String, dynamic>)
          : null,
      estado: json['estado'] != null
          ? RefResumoModel.fromJson(json['estado'] as Map<String, dynamic>)
          : null,
      pais: json['pais'] != null
          ? RefResumoModel.fromJson(json['pais'] as Map<String, dynamic>)
          : null,
      aldeia: json['aldeia'] != null
          ? RefResumoModel.fromJson(json['aldeia'] as Map<String, dynamic>)
          : null,
      terraIndigena: json['terra_indigena'] != null
          ? RefResumoModel.fromJson(json['terra_indigena'] as Map<String, dynamic>)
          : null,
      observacoes: json['observacoes'] as String?,
    );
  }
}
