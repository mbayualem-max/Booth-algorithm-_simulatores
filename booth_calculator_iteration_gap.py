from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.core.window import Window
from kivy.utils import platform
import traceback
import os


# ---------------- MODERN BUTTON ----------------

class ModernButton(Button):

    def __init__(self, bg=(0.1, 0.35, 0.75, 1), **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)
        self.color = (1, 1, 1, 1)
        self.bold = True
        self.font_size = 14

        with self.canvas.before:
            self.btn_color = Color(*bg)
            self.rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[12]
            )

        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


# ---------------- TABLE CELL ----------------

class TableCell(Label):

    def __init__(self, bg=(0.15, 0.15, 0.15, 1), **kwargs):
        super().__init__(**kwargs)
        self.color = (1, 1, 1, 1)
        self.font_size = 12
        self.halign = 'center'
        self.valign = 'middle'
        self.text_size = (None, None)

        with self.canvas.before:
            self.cell_color = Color(*bg)
            self.rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[5]
            )

        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


# ---------------- MAIN APP ----------------

class BoothApp(App):

    def build(self):
        self.steps = []
        self.current = 0
        self.final_result = None

        Window.clearcolor = (0.035, 0.045, 0.075, 1)

        main = BoxLayout(
            orientation='vertical',
            padding=10,
            spacing=8
        )

        with main.canvas.before:
            Color(0.035, 0.045, 0.075, 1)
            self.bg_rect = Rectangle(pos=main.pos, size=main.size)

        main.bind(pos=self.update_bg, size=self.update_bg)

        title = Label(
            text="[b]BOOTH'S ALGORITHM[/b]\n"
                 "[color=00CFFF]SIMULATOR[/color]",
            markup=True,
            font_size=22,
            size_hint_y=None,
            height=65
        )
        main.add_widget(title)

        self.m_input = self.make_input('Multiplicand (M)')
        self.q_input = self.make_input('Multiplier (Q)')
        self.bits = self.make_input('Enter Bit Size (n)', default='4')

        main.add_widget(self.m_input)
        main.add_widget(self.q_input)
        main.add_widget(self.bits)

        buttons = BoxLayout(size_hint_y=None, height=50, spacing=8)

        for name, func, color in [
            ('CALCULATE', self.calculate, (0.05, 0.35, 0.85, 1)),
            ('CLEAR', self.clear, (0.55, 0.30, 0.10, 1)),
            ('EXIT', self.exit_app, (0.75, 0.12, 0.15, 1))
        ]:
            button = ModernButton(text=name, bg=color)
            button.bind(on_press=func)
            buttons.add_widget(button)

        main.add_widget(buttons)

        self.counter = Label(
            text='STEP: 0',
            font_size=20,
            color=(0, 0.85, 1, 1),
            size_hint_y=None,
            height=42
        )
        main.add_widget(self.counter)

        scroll = ScrollView(do_scroll_x=True, do_scroll_y=True)
        self.content = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=10,
            padding=5
        )
        self.content.bind(
            minimum_height=self.content.setter('height')
        )
        scroll.add_widget(self.content)
        main.add_widget(scroll)

        nav = BoxLayout(size_hint_y=None, height=50, spacing=10)

        self.prev_btn = ModernButton(
            text='PREVIOUS', bg=(0.20, 0.28, 0.42, 1)
        )
        self.next_btn = ModernButton(
            text='NEXT', bg=(0.05, 0.55, 0.32, 1)
        )
        self.prev_btn.bind(on_press=self.previous)
        self.next_btn.bind(on_press=self.next)
        nav.add_widget(self.prev_btn)
        nav.add_widget(self.next_btn)
        main.add_widget(nav)

        self.update_buttons()
        return main

    def make_input(self, hint, default=''):
        return TextInput(
            text=default,
            hint_text=hint,
            multiline=False,
            input_filter='int',
            size_hint_y=None,
            height=48,
            background_normal='',
            background_active='',
            background_color=(0.12, 0.15, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.6, 0.7, 0.85, 1),
            cursor_color=(0, 0.8, 1, 1),
            padding=[15, 12],
            font_size=17
        )

    def update_bg(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size

    def heading(self, text):
        self.content.add_widget(
            Label(
                text='[b][color=00CFFF]' + text + '[/color][/b]',
                markup=True,
                font_size=18,
                size_hint_y=None,
                height=42
            )
        )

    # ---------------- CALCULATION ----------------

    def calculate(self, instance):
        try:
            if not self.m_input.text or not self.q_input.text:
                self.show_message('Please enter both M and Q.')
                return

            M = int(self.m_input.text)
            Q_original = int(self.q_input.text)
            n = int(self.bits.text)

            if n < 1 or n > 16:
                self.show_message('Bit size must be between 1 and 16.')
                return

            low = -(1 << (n - 1))
            high = (1 << (n - 1)) - 1

            if not (low <= M <= high and low <= Q_original <= high):
                self.show_message(
                    'For ' + str(n) + '-bit signed numbers, enter M and Q '
                    + 'between ' + str(low) + ' and ' + str(high) + '.'
                )
                return

            mask = (1 << n) - 1
            A = 0
            Q = Q_original & mask
            Q1 = 0
            self.steps = []

            self.steps.append({
                'step': 'Initial',
                'iteration': 0,
                'phase': 'Initial',
                'A': A,
                'Q': Q,
                'Q1': Q1,
                'operation': 'Initialize',
                'explanation': 'A = 0, Q = Multiplier, Q-1 = 0.'
            })

            for i in range(n):
                pair = ((Q & 1) << 1) | Q1

                if pair == 1:
                    operation = 'A = A + M'
                    explanation = '01 transition: Add M to A.'
                    A = (A + M) & mask
                elif pair == 2:
                    operation = 'A = A - M'
                    explanation = '10 transition: Subtract M from A.'
                    A = (A - M) & mask
                else:
                    operation = 'No operation'
                    explanation = (
                        format(pair, '02b') +
                        ' transition: No addition/subtraction; A unchanged.'
                    )

                # Save the state AFTER addition/subtraction, BEFORE shift.
                self.steps.append({
                    'step': str(i + 1) + ' (Op)',
                    'iteration': i + 1,
                    'phase': 'Operation',
                    'A': A,
                    'Q': Q,
                    'Q1': Q1,
                    'operation': operation,
                    'explanation': explanation
                })

                # Arithmetic right shift of the combined A-Q-Q1 register.
                combined = (A << (n + 1)) | (Q << 1) | Q1
                sign_bit = (A >> (n - 1)) & 1
                combined >>= 1
                if sign_bit:
                    combined |= (1 << (2 * n))

                A = (combined >> (n + 1)) & mask
                Q = (combined >> 1) & mask
                Q1 = combined & 1

                self.steps.append({
                    'step': str(i + 1) + ' (Shift)',
                    'iteration': i + 1,
                    'phase': 'Arithmetic Shift',
                    'A': A,
                    'Q': Q,
                    'Q1': Q1,
                    'operation': 'Arithmetic Right Shift',
                    'explanation': (
                        'Arithmetic right shift performed on A, Q and Q-1.\n'
                        + 'A = ' + format(A, '0' + str(n) + 'b')
                        + ', Q = ' + format(Q, '0' + str(n) + 'b')
                        + ', Q-1 = ' + str(Q1)
                    )
                })

            product_bits = (A << n) | Q
            decimal = product_bits
            if product_bits & (1 << (2 * n - 1)):
                decimal -= (1 << (2 * n))

            expected = M * Q_original
            if decimal != expected:
                self.show_message(
                    'Internal verification failed.\n'
                    + 'Calculated: ' + str(decimal)
                    + '\nExpected: ' + str(expected)
                )
                return

            self.final_result = {
                'binary': format(product_bits, '0' + str(2 * n) + 'b'),
                'decimal': decimal
            }
            self.current = 0
            self.show_table()

        except Exception:
            error_text = traceback.format_exc()
            self.save_error(error_text)
            self.show_message(
                'Calculation error. Details saved in booth_error.log.'
            )

    # ---------------- MESSAGE ----------------

    def show_message(self, message):
        self.content.clear_widgets()
        self.content.add_widget(
            Label(
                text=message,
                color=(1, 0.8, 0.8, 1),
                size_hint_y=None,
                height=100,
                font_size=15
            )
        )

    def save_error(self, error_text):
        try:
            path = os.path.join(self.user_data_dir, 'booth_error.log')
            with open(path, 'w', encoding='utf-8') as file:
                file.write(error_text)
        except Exception:
            pass

    # ---------------- TABLE ----------------

    def show_table(self):
        self.content.clear_widgets()
        n = int(self.bits.text)

        self.heading('BINARY REPRESENTATION')
        self.content.add_widget(
            Label(
                text=(
                    'M = ' + format(int(self.m_input.text) & ((1 << n) - 1),
                                    '0' + str(n) + 'b')
                    + '     Q = ' +
                    format(int(self.q_input.text) & ((1 << n) - 1),
                           '0' + str(n) + 'b')
                ),
                font_size=20,
                color=(1, 1, 1, 1),
                size_hint_y=None,
                height=50
            )
        )

        self.heading('EXECUTION TABLE')

        # Wide table with merged iteration cells and a small gap between iterations.
        table = BoxLayout(
            orientation='vertical',
            size_hint=(None, None),
            width=680,
            spacing=7
        )
        table.bind(minimum_height=table.setter('height'))

        headers = ['Iteration', 'A', 'Q', 'Q-1', 'Action']
        widths = [105, 95, 95, 75, 300]
        header_row = BoxLayout(
            orientation='horizontal',
            size_hint=(None, None),
            width=680,
            height=45,
            spacing=3
        )
        for index, header in enumerate(headers):
            header_row.add_widget(
                TableCell(
                    text=header,
                    bg=(0.08, 0.25, 0.48, 1),
                    size_hint=(None, None),
                    width=widths[index],
                    height=45,
                    bold=True
                )
            )
        table.add_widget(header_row)

        # Initial state is a single row.
        initial = self.steps[0]
        initial_row = BoxLayout(
            orientation='horizontal',
            size_hint=(None, None),
            width=680,
            height=52,
            spacing=3
        )
        initial_values = [
            '—',
            format(initial['A'], '0' + str(n) + 'b'),
            format(initial['Q'], '0' + str(n) + 'b'),
            str(initial['Q1']),
            initial['operation']
        ]
        initial_bg = (0.05, 0.42, 0.25, 1) if self.current == 0 else (0.10, 0.13, 0.19, 1)
        for col, value in enumerate(initial_values):
            initial_row.add_widget(TableCell(
                text=value, bg=initial_bg,
                size_hint=(None, None), width=widths[col], height=52
            ))
        table.add_widget(initial_row)

        # Each iteration has one shared Iteration cell spanning both phases.
        for iteration in range(1, n + 1):
            operation_row = self.steps[2 * iteration - 1]
            shift_row = self.steps[2 * iteration]
            group = BoxLayout(
                orientation='horizontal',
                size_hint=(None, None),
                width=680,
                height=104,
                spacing=3
            )

            op_active = (2 * iteration - 1) == self.current
            shift_active = (2 * iteration) == self.current
            group_bg = (0.05, 0.42, 0.25, 1) if (op_active or shift_active) else ((0.16, 0.20, 0.30, 1) if iteration % 2 == 0 else (0.10, 0.13, 0.19, 1))
            op_bg = group_bg
            shift_bg = group_bg
            iteration_bg = group_bg

            group.add_widget(TableCell(
                text=str(iteration), bg=iteration_bg,
                size_hint=(None, None), width=widths[0], height=104,
                bold=True
            ))

            column_values = [
                (format(operation_row['A'], '0' + str(n) + 'b'), format(shift_row['A'], '0' + str(n) + 'b')),
                (format(operation_row['Q'], '0' + str(n) + 'b'), format(shift_row['Q'], '0' + str(n) + 'b')),
                (str(operation_row['Q1']), str(shift_row['Q1'])),
                (operation_row['operation'], shift_row['operation'])
            ]
            for col, pair_values in enumerate(column_values, start=1):
                pair_column = BoxLayout(
                    orientation='vertical',
                    size_hint=(None, None),
                    width=widths[col],
                    height=104,
                    spacing=0
                )
                pair_column.add_widget(TableCell(
                    text=pair_values[0], bg=op_bg,
                    size_hint=(None, None), width=widths[col], height=52
                ))
                pair_column.add_widget(TableCell(
                    text=pair_values[1], bg=shift_bg,
                    size_hint=(None, None), width=widths[col], height=52
                ))
                group.add_widget(pair_column)

            table.add_widget(group)

        self.content.add_widget(table)
        self.heading('STEP EXPLANATION')

        row = self.steps[self.current]
        self.content.add_widget(
            Label(
                text=row['explanation'],
                color=(0.85, 0.9, 1, 1),
                size_hint_y=None,
                height=90,
                font_size=15
            )
        )

        if self.current == 0:
            self.counter.text = 'INITIAL STATE'
        else:
            self.counter.text = (
                'ITERATION: ' + str(row['iteration']) + '/'
                + str(n) + ' | ' + row['phase']
            )

        if self.current == len(self.steps) - 1:
            self.heading('FINAL RESULT')
            self.content.add_widget(
                Label(
                    text=(
                        'Binary: ' + self.final_result['binary']
                        + '\nDecimal: ' + str(self.final_result['decimal'])
                        + '\nVERIFICATION: CORRECT'
                    ),
                    color=(0.1, 1, 0.55, 1),
                    size_hint_y=None,
                    height=105,
                    font_size=18
                )
            )

        self.update_buttons()

    # ---------------- NAVIGATION ----------------

    def next(self, instance):
        if self.steps and self.current < len(self.steps) - 1:
            self.current += 1
            self.show_table()

    def previous(self, instance):
        if self.current > 0:
            self.current -= 1
            self.show_table()

    def update_buttons(self):
        if hasattr(self, 'prev_btn'):
            self.prev_btn.disabled = (self.current == 0)
        if hasattr(self, 'next_btn'):
            self.next_btn.disabled = (
                not self.steps or self.current >= len(self.steps) - 1
            )

    # ---------------- CLEAR ----------------

    def clear(self, instance):
        self.m_input.text = ''
        self.q_input.text = ''
        self.bits.text = '4'
        self.steps = []
        self.current = 0
        self.final_result = None
        self.content.clear_widgets()
        self.counter.text = 'STEP: 0'
        self.update_buttons()

    # ---------------- EXIT ----------------

    def exit_app(self, instance):
        App.get_running_app().stop()


# ---------------- RUN APPLICATION ----------------

if __name__ == '__main__':
    try:
        BoothApp().run()
    except Exception:
        error_text = traceback.format_exc()
        try:
            with open('booth_startup_error.log', 'w', encoding='utf-8') as f:
                f.write(error_text)
        except Exception:
            pass
        print(error_text)
