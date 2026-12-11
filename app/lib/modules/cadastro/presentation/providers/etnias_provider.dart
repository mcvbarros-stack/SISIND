import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../data/repositories/cadastro_repository.dart';
import '../../domain/entities/etnia.dart';

final etniasBuscaProvider = StateProvider<String>((ref) => '');

final etniasProvider = FutureProvider<List<Etnia>>((ref) async {
  final repo = ref.watch(cadastroRepositoryProvider);
  final busca = ref.watch(etniasBuscaProvider);
  return repo.listarEtnias(busca: busca);
});
