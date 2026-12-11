import 'terra_indigena_model.dart';

class PessoaDadosIndigenasModel {
  const PessoaDadosIndigenasModel({
    this.id,
    this.etniaId,
    this.etniaNomeInformado,
    this.terraIndigenaId,
    this.terraIndigenaNomeInformado,
    this.aldeiaId,
    this.aldeiaNomeInformado,
    this.municipioId,
    this.estadoId,
    this.paisId,
    this.observacoes,
  });

  final String? id;
  final String? etniaId;
  final String? etniaNomeInformado;
  final String? terraIndigenaId;
  final String? terraIndigenaNomeInformado;
  final String? aldeiaId;
  final String? aldeiaNomeInformado;
  final String? municipioId;
  final String? estadoId;
  final String? paisId;
  final String? observacoes;

  factory PessoaDadosIndigenasModel.fromJson(Map<String, dynamic> json) {
    return PessoaDadosIndigenasModel(
      id: json['id'] as String?,
      etniaId: json['etnia_id'] as String?,
      etniaNomeInformado: json['etnia_nome_informado'] as String?,
      terraIndigenaId: json['terra_indigena_id'] as String?,
      terraIndigenaNomeInformado: json['terra_indigena_nome_informado'] as String?,
      aldeiaId: json['aldeia_id'] as String?,
      aldeiaNomeInformado: json['aldeia_nome_informado'] as String?,
      municipioId: json['municipio_id'] as String?,
      estadoId: json['estado_id'] as String?,
      paisId: json['pais_id'] as String?,
      observacoes: json['observacoes'] as String?,
    );
  }
}

class PessoaModel {
  const PessoaModel({
    required this.id,
    required this.nomeCivil,
    this.nomeIndigena,
    this.nomeSocial,
    this.cpf,
    this.email,
    this.dataNascimento,
    this.sexo,
    this.racaCor,
    this.nomeMae,
    this.nomePai,
    this.aldeiaAtualId,
    this.consentimentoRegistrado = false,
    this.dadosIndigenas,
  });

  final String id;
  final String nomeCivil;
  final String? nomeIndigena;
  final String? nomeSocial;
  final String? cpf;
  final String? email;
  final String? dataNascimento;
  final String? sexo;
  final String? racaCor;
  final String? nomeMae;
  final String? nomePai;
  final String? aldeiaAtualId;
  final bool consentimentoRegistrado;
  final PessoaDadosIndigenasModel? dadosIndigenas;

  factory PessoaModel.fromJson(Map<String, dynamic> json) {
    return PessoaModel(
      id: json['id'] as String,
      nomeCivil: json['nome_civil'] as String,
      nomeIndigena: json['nome_indigena'] as String?,
      nomeSocial: json['nome_social'] as String?,
      cpf: json['cpf'] as String?,
      email: json['email'] as String?,
      dataNascimento: json['data_nascimento'] as String?,
      sexo: json['sexo'] as String?,
      racaCor: json['raca_cor'] as String?,
      nomeMae: json['nome_mae'] as String?,
      nomePai: json['nome_pai'] as String?,
      aldeiaAtualId: json['aldeia_atual_id'] as String?,
      consentimentoRegistrado: (json['consentimento_registrado'] as bool?) ?? false,
      dadosIndigenas: json['dados_indigenas'] != null
          ? PessoaDadosIndigenasModel.fromJson(
              json['dados_indigenas'] as Map<String, dynamic>,
            )
          : null,
    );
  }
}

class PessoaDuplicidadeCandidatoModel {
  const PessoaDuplicidadeCandidatoModel({
    required this.id,
    required this.nomeCivil,
    required this.score,
    this.nomeIndigena,
    this.dataNascimento,
    this.nomeMae,
    this.cpf,
    this.motivos = const [],
  });

  final String id;
  final String nomeCivil;
  final String? nomeIndigena;
  final String? dataNascimento;
  final String? nomeMae;
  final String? cpf;
  final int score;
  final List<String> motivos;

  factory PessoaDuplicidadeCandidatoModel.fromJson(Map<String, dynamic> json) {
    return PessoaDuplicidadeCandidatoModel(
      id: json['id'] as String,
      nomeCivil: json['nome_civil'] as String,
      nomeIndigena: json['nome_indigena'] as String?,
      dataNascimento: json['data_nascimento'] as String?,
      nomeMae: json['nome_mae'] as String?,
      cpf: json['cpf'] as String?,
      score: (json['score'] as num).toInt(),
      motivos: (json['motivos'] as List<dynamic>? ?? const [])
          .map((e) => e.toString())
          .toList(),
    );
  }
}

class ResidenciaHistoricoModel {
  const ResidenciaHistoricoModel({
    required this.id,
    required this.pessoaId,
    required this.dataInicio,
    this.aldeiaId,
    this.municipioId,
    this.dataFim,
    this.observacoes,
    this.aldeia,
    this.municipio,
  });

  final String id;
  final String pessoaId;
  final String? aldeiaId;
  final String? municipioId;
  final String dataInicio;
  final String? dataFim;
  final String? observacoes;
  final RefResumoModel? aldeia;
  final RefResumoModel? municipio;

  factory ResidenciaHistoricoModel.fromJson(Map<String, dynamic> json) {
    return ResidenciaHistoricoModel(
      id: json['id'] as String,
      pessoaId: json['pessoa_id'] as String,
      aldeiaId: json['aldeia_id'] as String?,
      municipioId: json['municipio_id'] as String?,
      dataInicio: json['data_inicio'] as String,
      dataFim: json['data_fim'] as String?,
      observacoes: json['observacoes'] as String?,
      aldeia: json['aldeia'] != null
          ? RefResumoModel.fromJson(json['aldeia'] as Map<String, dynamic>)
          : null,
      municipio: json['municipio'] != null
          ? RefResumoModel.fromJson(json['municipio'] as Map<String, dynamic>)
          : null,
    );
  }
}

class CsvImportErroLinhaModel {
  const CsvImportErroLinhaModel({
    required this.linha,
    required this.erro,
    this.nomeCivil,
  });

  final int linha;
  final String? nomeCivil;
  final String erro;

  factory CsvImportErroLinhaModel.fromJson(Map<String, dynamic> json) {
    return CsvImportErroLinhaModel(
      linha: (json['linha'] as num).toInt(),
      nomeCivil: json['nome_civil'] as String?,
      erro: json['erro'] as String,
    );
  }
}

class CsvImportResumoModel {
  const CsvImportResumoModel({
    required this.simulado,
    required this.totalLinhas,
    required this.importados,
    required this.duplicadosIgnorados,
    required this.erros,
    this.detalhesErros = const [],
  });

  final bool simulado;
  final int totalLinhas;
  final int importados;
  final int duplicadosIgnorados;
  final int erros;
  final List<CsvImportErroLinhaModel> detalhesErros;

  factory CsvImportResumoModel.fromJson(Map<String, dynamic> json) {
    return CsvImportResumoModel(
      simulado: (json['simulado'] as bool?) ?? false,
      totalLinhas: (json['total_linhas'] as num).toInt(),
      importados: (json['importados'] as num).toInt(),
      duplicadosIgnorados: (json['duplicados_ignorados'] as num).toInt(),
      erros: (json['erros'] as num).toInt(),
      detalhesErros: (json['detalhes_erros'] as List<dynamic>? ?? const [])
          .map((e) => CsvImportErroLinhaModel.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
