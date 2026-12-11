import 'terra_indigena_model.dart';

class PessoaResumoModel {
  const PessoaResumoModel({
    required this.id,
    required this.nomeCivil,
    this.nomeIndigena,
  });

  final String id;
  final String nomeCivil;
  final String? nomeIndigena;

  String get nomeExibicao =>
      (nomeIndigena != null && nomeIndigena!.isNotEmpty)
          ? '$nomeCivil ($nomeIndigena)'
          : nomeCivil;

  factory PessoaResumoModel.fromJson(Map<String, dynamic> json) {
    return PessoaResumoModel(
      id: json['id'] as String,
      nomeCivil: json['nome_civil'] as String,
      nomeIndigena: json['nome_indigena'] as String?,
    );
  }
}

class PessoaMigracaoModel {
  const PessoaMigracaoModel({
    required this.id,
    required this.pessoaId,
    required this.paisOrigemId,
    this.cidadeOrigem,
    this.dataEntrada,
    this.pontoEntrada,
    this.situacaoMigratoria,
    this.documentoTipo,
    this.documentoNumero,
    this.documentoValidade,
    this.instituicaoAcolhimentoId,
    this.dataAcolhimento,
    this.acompanhamentoAcnurOim = false,
    this.observacoes,
    this.pessoa,
    this.paisOrigem,
    this.instituicaoAcolhimento,
  });

  final String id;
  final String pessoaId;
  final String paisOrigemId;
  final String? cidadeOrigem;
  final String? dataEntrada;
  final String? pontoEntrada;
  final String? situacaoMigratoria;
  final String? documentoTipo;
  final String? documentoNumero;
  final String? documentoValidade;
  final String? instituicaoAcolhimentoId;
  final String? dataAcolhimento;
  final bool acompanhamentoAcnurOim;
  final String? observacoes;
  final PessoaResumoModel? pessoa;
  final RefResumoModel? paisOrigem;
  final RefResumoModel? instituicaoAcolhimento;

  factory PessoaMigracaoModel.fromJson(Map<String, dynamic> json) {
    return PessoaMigracaoModel(
      id: json['id'] as String,
      pessoaId: json['pessoa_id'] as String,
      paisOrigemId: json['pais_origem_id'] as String,
      cidadeOrigem: json['cidade_origem'] as String?,
      dataEntrada: json['data_entrada'] as String?,
      pontoEntrada: json['ponto_entrada'] as String?,
      situacaoMigratoria: json['situacao_migratoria'] as String?,
      documentoTipo: json['documento_tipo'] as String?,
      documentoNumero: json['documento_numero'] as String?,
      documentoValidade: json['documento_validade'] as String?,
      instituicaoAcolhimentoId: json['instituicao_acolhimento_id'] as String?,
      dataAcolhimento: json['data_acolhimento'] as String?,
      acompanhamentoAcnurOim: (json['acompanhamento_acnur_oim'] as bool?) ?? false,
      observacoes: json['observacoes'] as String?,
      pessoa: json['pessoa'] != null
          ? PessoaResumoModel.fromJson(json['pessoa'] as Map<String, dynamic>)
          : null,
      paisOrigem: json['pais_origem'] != null
          ? RefResumoModel.fromJson(json['pais_origem'] as Map<String, dynamic>)
          : null,
      instituicaoAcolhimento: json['instituicao_acolhimento'] != null
          ? RefResumoModel.fromJson(
              json['instituicao_acolhimento'] as Map<String, dynamic>,
            )
          : null,
    );
  }
}
