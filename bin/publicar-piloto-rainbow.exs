Logger.configure(level: :warning)
{:ok, _} = Application.ensure_all_started(:ecto_sql)
{:ok, _} = Ret.Repo.start_link()
config = Application.fetch_env!(:ret, Ret.AppConfig)
Application.put_env(:ret, Ret.AppConfig, Keyword.put(config, :caching?, false))

import Ecto.Query
alias Ret.{Hub, Repo, Scene, Storage}

[candidate] = System.argv()
expected = "ac8421ab79992b2568d70df694dc0fe04b5ff24360b781dfda77afd4a172bc32"
digest = fn chunks ->
  chunks |> Enum.reduce(:crypto.hash_init(:sha256), &:crypto.hash_update(&2, &1))
  |> :crypto.hash_final() |> Base.encode16(case: :lower)
end
^expected = digest.(File.stream!(candidate, [], 1_048_576))
base = Repo.one!(from s in Scene, where: s.scene_sid == "K6FXxSu")
       |> Repo.preload([:account, :model_owned_file, :screenshot_owned_file])
{:ok, _, chunks} = Storage.fetch(base.model_owned_file)
"f0b8d6686343e39d8a89936e384e398c8282d96afbe69813f1d095fe281415c9" = digest.(chunks)

{:ok, rooms} = Repo.transaction(fn ->
  control_name = "Xepa Gallery Rainbow A - Referencia"
  candidate_name = "Xepa Gallery Rainbow B - Merge"
  case Repo.all(from h in Hub, where: h.name in ^[control_name, candidate_name], preload: :scene) do
    [] ->
      key = SecureRandom.hex()
      {:ok, uuid} = Storage.store(candidate, "model/gltf-binary", key)
      {:ok, model} = Storage.promote(uuid, key, nil, base.account)
      revision = Scene.changeset(%Scene{}, base.account, model, base.screenshot_owned_file, nil, %{
        name: candidate_name, description: "Comparativo de primitivas Rainbow-passion",
        state: base.state, allow_remixing: false, allow_promotion: false
      }) |> Repo.insert!()
      for {name, scene} <- [{control_name, base}, {candidate_name, revision}] do
        Hub.changeset(%Hub{}, scene, %{name: name, room_size: 5})
        |> Ecto.Changeset.change(allow_promotion: false)
        |> Repo.insert!()
      end
    existing when length(existing) == 2 -> existing
    _ -> Repo.rollback(:partial_pilot)
  end
end, timeout: 120_000)

IO.puts("XEPA_PILOTS:" <> Poison.encode!(Enum.map(rooms, fn h ->
  %{name: h.name, hub: h.hub_sid, scene: h.scene.scene_sid}
end)))
