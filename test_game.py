import random

import streamlit as st


class Character:
    def __init__(self, name, power):
        self.name = name
        self.power = power
        self.hp = self.max_hp = 100
        self.mp = self.max_mp = 100

    def is_alive(self):
        return self.hp > 0

    def attack(self, target):
        if not self.is_alive() or not target.is_alive():
            return 0
        damage = min(target.hp, self.power)
        target.hp -= damage
        return damage

    def heal(self, target, strength):
        if not self.is_alive() or not target.is_alive() or self.mp < 25:
            return 0
        amount = min(strength, target.max_hp - target.hp)
        if amount:
            target.hp += amount
            self.mp -= 25
        return amount


class Battle:
    def __init__(self):
        self.heroes = [Character("드루이드", 20), Character("사제", 10)]
        self.monsters = [Character("붉은거미", 16), Character("푸른늑대", 14)]
        self.pending = self.heroes.copy()
        self.history = [[]]

    def survivors(self):
        return [hero for hero in self.heroes if hero.is_alive()]

    def won(self):
        return not any(enemy.is_alive() for enemy in self.monsters)

    def finished(self):
        return self.won() or not self.survivors()

    @property
    def actor(self):
        return None if self.finished() else self.pending[0]

    def heal_strength(self, target):
        if self.actor is self.heroes[1]:
            return 40
        return 30 if target is self.actor else 0

    def strike(self, attacker, target):
        damage = attacker.attack(target)
        event = f"⚔️ {attacker.name} → {target.name} −{damage} HP"
        if not target.is_alive():
            event += " (쓰러짐)"
        self.history[-1].append(event)

    def play_turn(self, target):
        actor = self.actor
        if actor is None or not target.is_alive():
            return

        if target in self.heroes:
            amount = actor.heal(target, self.heal_strength(target))
            if not amount:
                return
            self.history[-1].append(f"🌿 {actor.name} → {target.name} +{amount} HP")
        elif target in self.monsters:
            self.strike(actor, target)
        else:
            return

        self.pending.pop(0)
        if self.pending or self.won():
            return

        for enemy in self.monsters:
            targets = self.survivors()
            if enemy.is_alive() and targets:
                self.strike(enemy, random.choice(targets))

        self.pending = self.survivors()
        if self.pending:
            self.history.append([])


def restart():
    st.session_state.party_battle = Battle()


def show_status(character, icon):
    st.subheader(f"{icon} {character.name}")
    st.progress(character.hp / character.max_hp,
                text=f"HP {character.hp} / {character.max_hp}")
    st.caption(f"공격력 {character.power}" if character.is_alive() else "전투 불능")


def main():
    st.set_page_config(page_title="드루이드의 숲", page_icon="🌲")
    if "party_battle" not in st.session_state:
        restart()
    battle = st.session_state.party_battle
    actor = battle.actor

    st.title("🌲 드루이드의 숲")
    st.write("드루이드 → 사제 → 몬스터 순으로 진행합니다. 살아 있는 몬스터는 각각 아군 한 명을 무작위로 공격합니다.")
    if battle.won():
        st.success(f"🏆 승리! {len(battle.history)}라운드 만에 숲을 지켰습니다.")
    elif not actor:
        st.error("아군이 모두 쓰러졌습니다. 다시 도전해 보세요!")
    else:
        st.info(f"**{len(battle.history)}라운드 · {actor.name} 차례**　공격 또는 회복 대상을 선택하세요.")

    for column, hero, icon in zip(st.columns(2), battle.heroes, ["🧙", "🧝"]):
        with column.container(border=True):
            show_status(hero, icon)
            st.progress(hero.mp / hero.max_mp, text=f"MP {hero.mp} / {hero.max_mp}")
            strength = battle.heal_strength(hero)
            if strength:
                st.button(f"🌿 {hero.name} 회복 +{strength} (25 MP)",
                          on_click=battle.play_turn, args=(hero,),
                          disabled=not hero.is_alive() or hero.hp == hero.max_hp or actor.mp < 25,
                          width="stretch")
            elif actor:
                st.caption("사제는 자신과 드루이드를 회복할 수 있습니다.")

    for column, enemy, icon in zip(st.columns(2), battle.monsters, ["🕷️", "🐺"]):
        with column.container(border=True):
            show_status(enemy, icon)
            st.button(f"⚔️ {enemy.name} 공격", on_click=battle.play_turn,
                      args=(enemy,), disabled=not actor or not enemy.is_alive(),
                      type="primary", width="stretch")

    st.button("🔄 다시 시작", on_click=restart)
    st.subheader("전투 기록")
    for number, events in reversed(list(enumerate(battle.history, 1))):
        if events:
            st.markdown(f"**{number}라운드**  \n" + "  \n".join(events))


if __name__ == "__main__":
    main()
