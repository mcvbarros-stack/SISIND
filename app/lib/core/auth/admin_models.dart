class UsuarioAdminModel {
  const UsuarioAdminModel({
    required this.id,
    required this.nome,
    required this.email,
    required this.perfil,
    required this.permissoes,
    required this.ativo,
    required this.criadoEm,
  });

  final String id;
  final String nome;
  final String email;
  final String perfil;
  final List<String> permissoes;
  final bool ativo;
  final String criadoEm;

  factory UsuarioAdminModel.fromJson(Map<String, dynamic> json) {
    return UsuarioAdminModel(
      id: json['id'] as String,
      nome: json['nome'] as String,
      email: json['email'] as String,
      perfil: json['perfil'] as String,
      permissoes: (json['permissoes'] as List<dynamic>? ?? const [])
          .map((e) => e.toString())
          .toList(),
      ativo: (json['ativo'] as bool?) ?? true,
      criadoEm: (json['criado_em'] as String?) ?? '',
    );
  }
}

class PermissaoCatalogoModel {
  const PermissaoCatalogoModel({
    required this.codigo,
    required this.modulo,
    required this.descricao,
  });

  final String codigo;
  final String modulo;
  final String descricao;

  factory PermissaoCatalogoModel.fromJson(Map<String, dynamic> json) {
    return PermissaoCatalogoModel(
      codigo: json['codigo'] as String,
      modulo: json['modulo'] as String,
      descricao: json['descricao'] as String,
    );
  }
}

class CatalogoPerfisModel {
  const CatalogoPerfisModel({
    required this.perfis,
    required this.permissoesPadraoPorPerfil,
    required this.permissoesCatalogo,
  });

  final List<String> perfis;
  final Map<String, List<String>> permissoesPadraoPorPerfil;
  final List<PermissaoCatalogoModel> permissoesCatalogo;

  factory CatalogoPerfisModel.fromJson(Map<String, dynamic> json) {
    final mapaRaw =
        (json['permissoes_padrao_por_perfil'] as Map<String, dynamic>?) ??
            const <String, dynamic>{};
    final mapa = <String, List<String>>{};
    for (final entry in mapaRaw.entries) {
      mapa[entry.key] = (entry.value as List<dynamic>? ?? const [])
          .map((e) => e.toString())
          .toList();
    }
    return CatalogoPerfisModel(
      perfis: (json['perfis'] as List<dynamic>? ?? const [])
          .map((e) => e.toString())
          .toList(),
      permissoesPadraoPorPerfil: mapa,
      permissoesCatalogo:
          (json['permissoes_catalogo'] as List<dynamic>? ?? const [])
              .map(
                (e) => PermissaoCatalogoModel.fromJson(e as Map<String, dynamic>),
              )
              .toList(),
    );
  }
}

class AuditoriaItemModel {
  const AuditoriaItemModel({
    required this.id,
    required this.acao,
    required this.schemaNome,
    required this.tabelaNome,
    required this.criadoEm,
    this.usuarioId,
    this.registroId,
    this.ipOrigem,
  });

  final String id;
  final String? usuarioId;
  final String acao;
  final String schemaNome;
  final String tabelaNome;
  final String? registroId;
  final String? ipOrigem;
  final String criadoEm;

  factory AuditoriaItemModel.fromJson(Map<String, dynamic> json) {
    return AuditoriaItemModel(
      id: json['id'] as String,
      usuarioId: json['usuario_id'] as String?,
      acao: json['acao'] as String,
      schemaNome: json['schema_nome'] as String,
      tabelaNome: json['tabela_nome'] as String,
      registroId: json['registro_id'] as String?,
      ipOrigem: json['ip_origem'] as String?,
      criadoEm: (json['criado_em'] as String?) ?? '',
    );
  }
}
