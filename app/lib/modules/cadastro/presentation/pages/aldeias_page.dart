// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../data/models/aldeia_model.dart';
import '../../data/models/pais_model.dart';
import '../../data/models/terra_indigena_model.dart';
import '../../data/repositories/cadastro_repository.dart';

class AldeiasPage extends ConsumerStatefulWidget {
  const AldeiasPage({super.key});

  @override
  ConsumerState<AldeiasPage> createState() => _AldeiasPageState();
}

class _AldeiasPageState extends ConsumerState<AldeiasPage> {
  String _busca = '';
  bool _carregando = true;
  String? _erro;
  List<AldeiaModel> _itens = const [];
  List<TerraIndigenaModel> _tis = const [];
  List<PaisModel> _paises = const [];
  List<RefResumoModel> _estados = const [];

  static const _contextos = <MapEntry<String, String>>[
    MapEntry('TERRA_INDIGENA', 'Dentro de Terra Indígena'),
    MapEntry('FORA_TI_RURAL', 'Fora de TI (Rural)'),
    MapEntry('CONTEXTO_URBANO', 'Contexto Urbano'),
    MapEntry('ACAMPAMENTO_ABRIGO', 'Acampamento / Abrigo'),
  ];

  @override
  void initState() {
    super.initState();
    _carregarTudo();
  }

  String? _idBrasil(List<PaisModel> paises) {
    for (final p in paises) {
      if (p.codigoIso.toUpperCase() == 'BRA' || p.nome.toLowerCase() == 'brasil') {
        return p.id;
      }
    }
    return paises.isNotEmpty ? paises.first.id : null;
  }

  Future<void> _carregarTudo() async {
    setState(() {
      _carregando = true;
      _erro = null;
    });
    try {
      final repo = ref.read(cadastroRepositoryProvider);
      final results = await Future.wait([
        repo.listarAldeias(busca: _busca),
        repo.listarTerrasIndigenas(),
        repo.listarPaises(),
        repo.listarEstados(),
      ]);
      if (!mounted) return;
      setState(() {
        _itens = results[0] as List<AldeiaModel>;
        _tis = results[1] as List<TerraIndigenaModel>;
        _paises = results[2] as List<PaisModel>;
        _estados = results[3] as List<RefResumoModel>;
        _carregando = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _erro = e.toString();
        _carregando = false;
      });
    }
  }

  Future<void> _abrirFormulario({AldeiaModel? existente}) async {
    final repo = ref.read(cadastroRepositoryProvider);
    // Garante lista atualizada de Terras Indígenas antes de abrir o menu suspenso
    try {
      final tisAtualizadas = await repo.listarTerrasIndigenas();
      if (mounted) {
        setState(() => _tis = tisAtualizadas);
      }
    } catch (_) {}

    final formKey = GlobalKey<FormState>();
    final nomeCtrl = TextEditingController(text: existente?.nome ?? '');
    final funaiCtrl = TextEditingController(text: existente?.codigoFunai ?? '');
    final ibgeCtrl = TextEditingController(text: existente?.codigoIbge ?? '');
    final latCtrl = TextEditingController(
      text: existente?.latitude != null ? existente!.latitude.toString() : '',
    );
    final lngCtrl = TextEditingController(
      text: existente?.longitude != null ? existente!.longitude.toString() : '',
    );
    final dseiCtrl = TextEditingController(text: existente?.dsei ?? '');
    final poloCtrl = TextEditingController(text: existente?.poloBase ?? '');
    final popCtrl = TextEditingController(
      text: existente?.populacaoEstimada != null ? existente!.populacaoEstimada.toString() : '',
    );
    final internetCtrl = TextEditingController(text: existente?.acessoInternet ?? 'Starlink');
    final obsCtrl = TextEditingController(text: existente?.observacoes ?? '');

    String? tiId = existente?.terraIndigenaId;
    String? paisId = existente?.paisId ?? _idBrasil(_paises);
    String? estadoId = existente?.estadoId;
    String? municipioId = existente?.municipioId;
    String contexto = existente?.contextoTerritorial ?? 'TERRA_INDIGENA';
    bool coordRestrita = existente?.coordenadaRestrita ?? true;

    List<RefResumoModel> estadosPais = paisId != null
        ? await repo.listarEstados(paisId: paisId)
        : List<RefResumoModel>.from(_estados);
    List<RefResumoModel> municipiosEstado = estadoId != null
        ? await repo.listarMunicipios(estadoId: estadoId)
        : const [];

    if (!mounted) return;

    final salvou = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: Text(existente == null ? 'Nova Aldeia / Comunidade' : 'Editar Aldeia'),
          content: SizedBox(
            width: 560,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    TextFormField(
                      controller: nomeCtrl,
                      decoration: const InputDecoration(labelText: 'Nome da Aldeia *'),
                      validator: (v) =>
                          (v == null || v.trim().length < 2) ? 'Informe o nome da aldeia' : null,
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: funaiCtrl,
                            decoration: const InputDecoration(labelText: 'Código FUNAI'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: ibgeCtrl,
                            decoration: const InputDecoration(labelText: 'Código IBGE'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('aldeia_ti_${_tis.length}_$tiId'),
                      initialValue: _tis.any((t) => t.id == tiId) ? tiId : null,
                      isExpanded: true,
                      decoration: InputDecoration(
                        labelText: 'Terra Indígena (opcional)',
                        helperText: _tis.isEmpty
                            ? 'Nenhuma Terra Indígena cadastrada ainda — cadastre em "Terras Indígenas"'
                            : null,
                      ),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Fora de Terra Indígena / Não vinculada'),
                        ),
                        ..._tis.map(
                          (ti) => DropdownMenuItem<String?>(
                            value: ti.id,
                            child: Text(ti.nome, overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => tiId = v),
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String>(
                      initialValue: contexto,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Contexto Territorial'),
                      items: _contextos
                          .map((c) => DropdownMenuItem(value: c.key, child: Text(c.value)))
                          .toList(),
                      onChanged: (v) => setDialogState(() => contexto = v ?? 'TERRA_INDIGENA'),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: latCtrl,
                            decoration: const InputDecoration(
                              labelText: 'Latitude',
                              hintText: 'Ex.: 2.823500',
                            ),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: lngCtrl,
                            decoration: const InputDecoration(
                              labelText: 'Longitude',
                              hintText: 'Ex.: -60.675800',
                            ),
                          ),
                        ),
                      ],
                    ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('Restringir coordenadas exatas (LGPD / FUNAI)'),
                      value: coordRestrita,
                      onChanged: (v) => setDialogState(() => coordRestrita = v),
                    ),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('aldeia_pais_$paisId'),
                      initialValue: _paises.any((p) => p.id == paisId) ? paisId : null,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'País'),
                      items: _paises
                          .map(
                            (p) => DropdownMenuItem<String?>(
                              value: p.id,
                              child: Text(p.nome, overflow: TextOverflow.ellipsis),
                            ),
                          )
                          .toList(),
                      onChanged: (v) async {
                        setDialogState(() {
                          paisId = v;
                          estadoId = null;
                          municipioId = null;
                          estadosPais = const [];
                          municipiosEstado = const [];
                        });
                        if (v != null) {
                          final ests = await repo.listarEstados(paisId: v);
                          setDialogState(() => estadosPais = ests);
                        }
                      },
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('aldeia_uf_${paisId}_${estadosPais.length}_$estadoId'),
                      initialValue:
                          estadosPais.any((e) => e.id == estadoId) ? estadoId : null,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Estado (UF) *'),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Selecione o estado'),
                        ),
                        ...estadosPais.map(
                          (e) => DropdownMenuItem<String?>(
                            value: e.id,
                            child: Text(e.nome, overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                      validator: (v) => v == null ? 'Selecione o estado' : null,
                      onChanged: (v) async {
                        setDialogState(() {
                          estadoId = v;
                          municipioId = null;
                          municipiosEstado = const [];
                        });
                        if (v != null) {
                          final muns = await repo.listarMunicipios(estadoId: v);
                          setDialogState(() => municipiosEstado = muns);
                        }
                      },
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('aldeia_mun_${estadoId}_${municipiosEstado.length}_$municipioId'),
                      initialValue: municipiosEstado.any((m) => m.id == municipioId)
                          ? municipioId
                          : null,
                      isExpanded: true,
                      decoration: InputDecoration(
                        labelText: 'Município *',
                        helperText: estadoId == null
                            ? 'Selecione primeiro o Estado (UF)'
                            : null,
                      ),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Selecione o município'),
                        ),
                        ...municipiosEstado.map(
                          (m) => DropdownMenuItem<String?>(
                            value: m.id,
                            child: Text(m.nome, overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                      validator: (v) => v == null ? 'Selecione o município' : null,
                      onChanged: (v) => setDialogState(() => municipioId = v),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: dseiCtrl,
                            decoration: const InputDecoration(labelText: 'DSEI'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: poloCtrl,
                            decoration: const InputDecoration(labelText: 'Polo Base'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: popCtrl,
                            decoration: const InputDecoration(labelText: 'População estimada'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: internetCtrl,
                            decoration: const InputDecoration(labelText: 'Conectividade'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: obsCtrl,
                      maxLines: 2,
                      decoration: const InputDecoration(labelText: 'Observações'),
                    ),
                  ],
                ),
              ),
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancelar')),
            FilledButton(
              onPressed: () async {
                if (!formKey.currentState!.validate()) return;
                final payload = <String, dynamic>{
                  'nome': nomeCtrl.text.trim(),
                  'codigo_funai': funaiCtrl.text.trim().isEmpty ? null : funaiCtrl.text.trim(),
                  'codigo_ibge': ibgeCtrl.text.trim().isEmpty ? null : ibgeCtrl.text.trim(),
                  'terra_indigena_id': tiId,
                  'municipio_id': municipioId,
                  'estado_id': estadoId,
                  'pais_id': paisId,
                  'latitude': double.tryParse(latCtrl.text.trim().replaceAll(',', '.')),
                  'longitude': double.tryParse(lngCtrl.text.trim().replaceAll(',', '.')),
                  'coordenada_restrita': coordRestrita,
                  'contexto_territorial': contexto,
                  'dsei': dseiCtrl.text.trim().isEmpty ? null : dseiCtrl.text.trim(),
                  'polo_base': poloCtrl.text.trim().isEmpty ? null : poloCtrl.text.trim(),
                  'populacao_estimada': int.tryParse(popCtrl.text.trim()),
                  'acesso_internet':
                      internetCtrl.text.trim().isEmpty ? null : internetCtrl.text.trim(),
                  'observacoes': obsCtrl.text.trim().isEmpty ? null : obsCtrl.text.trim(),
                };
                try {
                  if (existente == null) {
                    await repo.criarAldeia(payload);
                  } else {
                    await repo.atualizarAldeia(existente.id, payload);
                  }
                  if (ctx.mounted) Navigator.pop(ctx, true);
                } catch (e) {
                  if (!ctx.mounted) return;
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Erro ao salvar aldeia: $e')),
                  );
                }
              },
              child: const Text('Salvar'),
            ),
          ],
        ),
      ),
    );

    if (salvou == true) {
      await _carregarTudo();
    }
  }

  Future<void> _excluir(AldeiaModel item) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir Aldeia'),
        content: Text('Deseja excluir logicamente "${item.nome}"?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancelar')),
          FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Excluir')),
        ],
      ),
    );
    if (confirmar == true) {
      await ref.read(cadastroRepositoryProvider).excluirAldeia(item.id);
      await _carregarTudo();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Aldeias e Comunidades'),
        actions: [
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _carregarTudo,
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => _abrirFormulario(),
        icon: const Icon(Icons.add_location_alt_outlined),
        label: const Text('Nova Aldeia'),
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(16),
            child: TextField(
              decoration: const InputDecoration(
                labelText: 'Buscar Aldeia (tolerante a acentos)',
                prefixIcon: Icon(Icons.search),
              ),
              onSubmitted: (v) {
                _busca = v;
                _carregarTudo();
              },
            ),
          ),
          Expanded(
            child: _carregando
                ? const Center(child: CircularProgressIndicator())
                : _erro != null
                    ? Center(child: Text('Erro: $_erro'))
                    : _itens.isEmpty
                        ? const Center(child: Text('Nenhuma aldeia cadastrada.'))
                        : ListView.separated(
                            itemCount: _itens.length,
                            separatorBuilder: (_, _) => const Divider(height: 1),
                            itemBuilder: (ctx, i) {
                              final a = _itens[i];
                              final coords = (a.latitude != null && a.longitude != null)
                                  ? 'GPS: ${a.latitude}, ${a.longitude}'
                                  : (a.coordenadaRestrita ? 'GPS restrito' : 'Sem GPS');
                              return ListTile(
                                title: Text(a.nome),
                                subtitle: Text(
                                  [
                                    if (a.codigoFunai != null) 'FUNAI: ${a.codigoFunai}',
                                    if (a.codigoIbge != null) 'IBGE: ${a.codigoIbge}',
                                    if (a.dsei != null) 'DSEI: ${a.dsei}',
                                    coords,
                                  ].join(' • '),
                                ),
                                trailing: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    IconButton(
                                      icon: const Icon(Icons.edit_outlined),
                                      onPressed: () => _abrirFormulario(existente: a),
                                    ),
                                    IconButton(
                                      icon: const Icon(Icons.delete_outline),
                                      onPressed: () => _excluir(a),
                                    ),
                                  ],
                                ),
                              );
                            },
                          ),
          ),
        ],
      ),
    );
  }
}
