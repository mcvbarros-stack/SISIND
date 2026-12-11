class PaisModel {
  const PaisModel({
    required this.id,
    required this.codigoIso,
    required this.nome,
  });

  final String id;
  final String codigoIso;
  final String nome;

  factory PaisModel.fromJson(Map<String, dynamic> json) {
    return PaisModel(
      id: json['id'] as String,
      codigoIso: json['codigo_iso'] as String,
      nome: json['nome'] as String,
    );
  }
}
