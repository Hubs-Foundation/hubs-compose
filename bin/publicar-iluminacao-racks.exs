Logger.configure(level: :warning)
{:ok, _} = Application.ensure_all_started(:ecto_sql)
{:ok, _} = Ret.Repo.start_link()
config = Application.fetch_env!(:ret, Ret.AppConfig)
Application.put_env(:ret, Ret.AppConfig, Keyword.put(config, :caching?, false))

defmodule PublishRackLighting do
  import Ecto.Query
  alias Ret.{Hub, Repo, Scene, Storage}

  @room "nmSKpn8"
  @origin "https://hubs.local:4000"
  @previous_scene "XQLMReZ"
  @base_sha "ee9607efc64a3eb214bca74cfdbce56acd54e861c75f488082826451c13cf500"
  @rack_sha "58fc66481f704f0e57f953ac30bf335ebeb950bad7d806aa9efcda9d3fb8b798"
  @old_rack @origin <> "/files/5b6bd97a-6199-44b2-817c-7d3f2788e4d2.glb"
  @release "rack-iluminacao-v1"

  def run(candidate, staged_base) do
    if digest(File.read!(candidate)) != @rack_sha, do: raise("SHA-256 da candidata diverge")

    Repo.transaction(fn ->
      hub = Repo.one!(from h in Hub, where: h.hub_sid == @room, lock: "FOR UPDATE")
      scene = Repo.get!(Scene, hub.scene_id)
      release = (hub.user_data || %{})["xepa_rack_lighting"]

      cond do
        release && release["version"] == @release && release["scene"] == scene.scene_sid ->
          release

        scene.scene_sid == @previous_scene ->
          publish(hub, scene, candidate, staged_base)

        true ->
          Repo.rollback({:unexpected_scene, scene.scene_sid})
      end
    end, timeout: 120_000)
  end

  defp publish(hub, scene, candidate, staged_base) do
    scene = Repo.preload(scene, [:account, :model_owned_file, :screenshot_owned_file])
    {:ok, _, data} = Storage.fetch(scene.model_owned_file)
    base = IO.iodata_to_binary(Enum.to_list(data))
    if digest(base) != @base_sha, do: Repo.rollback(:unexpected_base_hash)

    <<"glTF", 2::little-32, _::little-32, length::little-32, "JSON",
      json::binary-size(length), tail::binary>> = base

    zones =
      Poison.decode!(json)["nodes"]
      |> Enum.find(&(&1["name"] == "XEPA_PILOTO_PORTA_DC"))
      |> get_in(["extras", "xepa_zones", "zones"])

    [%{"src" => @old_rack}] = Enum.filter(zones, &(&1["id"] == "dc-sala-racks"))
    [_] = :binary.matches(json, @old_rack)
    rack = store(candidate, scene.account)
    rack_url = @origin <> "/files/" <> rack.owned_file_uuid <> ".glb"
    ^length = byte_size(:binary.replace(json, @old_rack, rack_url))
    new_json = :binary.replace(json, @old_rack, rack_url)
    total = byte_size(base)
    File.write!(staged_base, ["glTF", <<2::little-32, total::little-32, length::little-32>>,
      "JSON", new_json, tail])
    model = store(staged_base, scene.account)

    revision =
      Scene.changeset(%Scene{}, scene.account, model, scene.screenshot_owned_file, nil, %{
        name: scene.name,
        description: scene.description,
        state: scene.state,
        attribution: scene.attribution,
        attributions: scene.attributions,
        allow_remixing: scene.allow_remixing,
        allow_promotion: scene.allow_promotion
      })
      |> Repo.insert!()

    release = %{
      "version" => @release,
      "room" => @room,
      "scene" => revision.scene_sid,
      "previous_scene" => scene.scene_sid,
      "previous_base" => scene.model_owned_file.owned_file_uuid,
      "base" => model.owned_file_uuid,
      "base_sha256" => digest(File.read!(staged_base)),
      "rack_url" => rack_url,
      "rack_sha256" => @rack_sha,
      "url" => @origin <> "/" <> @room <> "/" <> hub.slug
    }

    hub
    |> Hub.changeset_for_new_scene(revision)
    |> Ecto.Changeset.put_change(:user_data, Map.put(hub.user_data || %{}, "xepa_rack_lighting", release))
    |> Repo.update!()

    release
  end

  defp store(path, account) do
    key = SecureRandom.hex()
    {:ok, uuid} = Storage.store(path, "model/gltf-binary", key)
    {:ok, file} = Storage.promote(uuid, key, nil, account)
    file
  end

  defp digest(data), do: Base.encode16(:crypto.hash(:sha256, data), case: :lower)
end

[candidate, staged_base] = System.argv()
{:ok, release} = PublishRackLighting.run(candidate, staged_base)
IO.puts("XEPA_RELEASE:" <> Poison.encode!(release))
