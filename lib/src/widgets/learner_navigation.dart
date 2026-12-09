import 'package:flutter/material.dart';

class LearnerNavigation extends StatelessWidget {
  const LearnerNavigation({
    super.key,
    required this.index,
    required this.onSelected,
  });

  final int index;
  final ValueChanged<int> onSelected;

  static const _destinations = [
    NavigationDestination(
        icon: Icon(Icons.home_outlined),
        selectedIcon: Icon(Icons.home_rounded),
        label: 'Trang chủ'),
    NavigationDestination(
        icon: Icon(Icons.menu_book_outlined),
        selectedIcon: Icon(Icons.menu_book_rounded),
        label: 'Bài học'),
    NavigationDestination(
        icon: Icon(Icons.headphones_outlined),
        selectedIcon: Icon(Icons.headphones_rounded),
        label: 'Nghe'),
    NavigationDestination(
        icon: Icon(Icons.record_voice_over_outlined),
        selectedIcon: Icon(Icons.record_voice_over_rounded),
        label: 'Đọc'),
    NavigationDestination(
        icon: Icon(Icons.draw_outlined),
        selectedIcon: Icon(Icons.draw_rounded),
        label: 'Viết tay'),
    NavigationDestination(
        icon: Icon(Icons.fact_check_outlined),
        selectedIcon: Icon(Icons.fact_check_rounded),
        label: 'Kiểm tra'),
    NavigationDestination(
        icon: Icon(Icons.person_outline_rounded),
        selectedIcon: Icon(Icons.person_rounded),
        label: 'Cá nhân'),
  ];

  Future<void> _explore(BuildContext context) async {
    final result = await showModalBottomSheet<int>(
      context: context,
      showDragHandle: true,
      builder: (context) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 0, 12, 24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Padding(
                padding: const EdgeInsets.all(12),
                child: Text('Luyện kỹ năng',
                    style: Theme.of(context).textTheme.titleLarge),
              ),
              for (final destination in [2, 3, 5])
                ListTile(
                  contentPadding:
                      const EdgeInsets.symmetric(horizontal: 20, vertical: 6),
                  leading: _destinations[destination].icon,
                  title: Text(_destinations[destination].label),
                  trailing: const Icon(Icons.arrow_forward_rounded, size: 20),
                  onTap: () => Navigator.of(context).pop(destination),
                ),
            ],
          ),
        ),
      ),
    );
    if (result != null) onSelected(result);
  }

  @override
  Widget build(BuildContext context) {
    final mobile = MediaQuery.sizeOf(context).width < 600;
    const mobileTabs = [0, 1, 4, -1, 6];
    return DecoratedBox(
      decoration: BoxDecoration(
        border: Border(
            top: BorderSide(
                color: Theme.of(context)
                    .colorScheme
                    .outlineVariant
                    .withValues(alpha: .5))),
      ),
      child: NavigationBar(
        selectedIndex: mobile
            ? (mobileTabs.contains(index) ? mobileTabs.indexOf(index) : 3)
            : index,
        onDestinationSelected: (value) {
          if (mobile && value == 3) {
            _explore(context);
          } else {
            onSelected(mobile ? mobileTabs[value] : value);
          }
        },
        destinations: mobile
            ? [
                _destinations[0],
                _destinations[1],
                _destinations[4],
                const NavigationDestination(
                  icon: Icon(Icons.grid_view_outlined),
                  selectedIcon: Icon(Icons.grid_view_rounded),
                  label: 'Khám phá',
                ),
                _destinations[6],
              ]
            : _destinations,
      ),
    );
  }
}
