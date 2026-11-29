Logger.configure(level: :warning)
{:ok, _} = Application.ensure_all_started(:ecto_sql)
{:ok, _} = Ret.Repo.start_link()
config = Application.fetch_env!(:ret, Ret.AppConfig)
Application.put_env(:ret, Ret.AppConfig, Keyword.put(config, :caching?, false))

import Ecto.Query
alias Ret.{Hub, Repo, Scene, Storage}
[candidate] = System.argv()
sha = File.stream!(candidate, [], 1_048_576) |> Enum.reduce(:crypto.hash_init(:sha256), &:crypto.hash_update(&2, &1)) |> :crypto.hash_final() |> Base.encode16(case: :lower)
if sha != "49f02d748b2f968f5f80ffeb78dfda424f88bb6b3d404444cfa5d4b2f806886c", do: raise("SHA-256 do modelo do Festival diverge")

{:ok, release} =
  Repo.transaction(fn ->
    hub = Repo.one!(from h in Hub, where: h.hub_sid == "nmSKpn8", lock: "FOR UPDATE")
    base = Repo.get!(Scene, hub.scene_id) |> Repo.preload([:account, :model_owned_file, :screenshot_owned_file])
    previous_release = (hub.user_data || %{})["xepa_festival"]
    cond do
      previous_release && previous_release["scene"] == base.scene_sid ->
        previous_release

      base.scene_sid == "964kMxm" && base.model_owned_file.owned_file_uuid == "279362db-9726-4aa2-82cf-ab2a76427bc5" ->
        key = SecureRandom.hex()
        {:ok, uuid} = Storage.store(candidate, "model/gltf-binary", key)
        {:ok, model} = Storage.promote(uuid, key, nil, base.account)

        revision =
          Scene.changeset(%Scene{}, base.account, model, base.screenshot_owned_file, nil, %{
            name: base.name, description: base.description, state: base.state,
            attribution: base.attribution, attributions: base.attributions,
            allow_remixing: base.allow_remixing, allow_promotion: base.allow_promotion
          })
          |> Repo.insert!()

        release = %{
          "hub" => hub.hub_sid, "scene" => revision.scene_sid, "model" => model.owned_file_uuid,
          "previous_scene" => base.scene_sid, "previous_model" => base.model_owned_file.owned_file_uuid,
          "sha256" => sha, "festival_reference" => "QGkzUWA",
          "url" => "https://hubs.local:4000/#{hub.hub_sid}/#{hub.slug}"
        }

        hub
        |> Hub.changeset_for_new_scene(revision)
        |> Ecto.Changeset.put_change(:user_data, Map.put(hub.user_data || %{}, "xepa_festival", release))
        |> Repo.update!()

        release

      true ->
        Repo.rollback({:unexpected_pilot_scene, base.scene_sid})
    end
  end, timeout: 120_000)

IO.puts("XEPA_RELEASE:" <> Poison.encode!(release))

